"""Myths in Ink, film 3 (Isis and Osiris): cards, the source tag, maps, timelines, tables (design 4 and 5d).

Built on film 2's cards.py (imported as C: lettering, label, fit_size, _fit, title-safe cameras, map halo labels,
dotted lines, wrapping). Every function inks into an ink2.Sketch from film-local time t0 and is fully drawn by
t0 + dur (C._fit squeezes, never stretches); each returns a dict of anchors. World px, 1920 x 1080, laid out for
the still camera (1, 960, 540); full cards survive C.card_cam's slow push-in (the border stays in frame).

Rules kept here
  - The accent (sk.red, EGYPTIAN BLUE in this film) appears on cards ONLY as the thin rule under a reference or a
    title (blue_rule), the drift line of the chest on the sea (map_card drift=True) and nothing else.
  - Nothing is written in hieroglyphs: English only. Lettering never overlaps lettering (check with layout_issues).
  - TAG_BOX (lower-left 420 x 90 px) belongs to the source tag: no other lettering of this module goes there
    (references sit lower RIGHT). The full-card border's lotus bud sits in that corner, but full cards are the film's
    own voice and carry no tag; on pictures with a tag, use no border.
  - Minimum lettering: quotes 66, labels 42, references 34+ (C.Q_MIN, C.LBL_MIN, C.REF_MIN); small lettering appears
    fast and whole (C._text). The tag itself is the one exception (fit to 420 px, never under 30 px).

Public API
  Furniture
    lotus_border(sk, rect=CARD_RECT, t0=0, dur=1.6, gap=12, inset=26, w=2.0, a=1.0)
        a plain double ruled border; a closed lotus BUD on a short curved stem at the lower-left corner; the rules
        ink in FROM the bud and run round the card (outer rule anticlockwise, inner just after).
        -> {'outer': rect of the outer rule, 'inner': rect of the inner rule, 'bud': (x, y) bud centre, 'corner'}
    blue_rule(sk, x, y, w=110, t0=None, dur=0.4)   = C.accent_rule (the card's one blue rule, centred on x)
    ink_tag(sk, text, t0=None, x=104, y=1000, rule=True, dur=0.04)   the SOURCE TAG, lower left, whole at once
        (dur 0.04 = one frame, so the engine's lettering wipe never shows). text: a TAGS key or any string; small
        spaced capitals fit to TAG_W (400 px) from 36 px down to 30 px; a tag too long for one line ('PAPYRUS
        CHESTER BEATTY I, c. 1147 BCE') goes on two lines, name over date, inside TAG_BOX.
        -> {'box', 'size', 'txt', 'lines'}
        TAGS = {'PLU', 'PT', 'HYMN', 'HDT', 'CB', 'BD'} (US = the film's own voice: no tag). TAG_BOX = (96, 936, 516, 1026)
    layout_issues(sk, i0=0, tag=False) -> list of strings: text items overlapping each other, or entering TAG_BOX
        (tag=True: the tag's own lettering is allowed there). Use in still/demo checks.
  Cards
    chapter_card(sk, numeral, title, t0=0, dur=2.8, rect=CARD_RECT, border_pre=False)
        -> {'inner', 'numeral_y', 'rule_y', 'title_y', 'bud'}      CHAPTERS = {'I'..'VI'}
    chapter_shot(start, end, numeral, title=None, seed=5, border_pre=False) -> myth.Shot (4 s, card_cam push-in)
    quote_card(sk, lines, ref, translator='trans. Babbitt, 1936', t0=0, dur=4.0, highlight=None, size=70, cy=470,
               quotes=True)   English, italic, centred; reference + translator lower right, blue rule under them.
        -> {'lines': [(x0, y, x1)], 'highlight', 'ref_xy', 'rule_y'}
    QUOTES = {key: (lines, ref, translator)}: Q-numbers of design 2b, copied exactly (a selection; add more the same way)
    quote_from_key(sk, key, t0, dur, **kw)
    word_card(sk, t0=0, dur=3.0)          CATTLE = OFFICE / 'one Egyptian word, two meanings'; ref lower right.
    crosslink_card(sk, t0=0, dur=3.0, text='Demeter at Eleusis: see Persephone and Hades')
        the part before ':' large italic, the rest small capitals under a blue rule.
    family_tree(sk, t0=0, dur=5.0, card=True)   GEB + NUT > OSIRIS, ISIS, SET, NEPHTHYS; OSIRIS + ISIS > HORUS
        -> {'pos': {name: (x, y)}}
    versions_table(sk, kind, t0=0, dur=5.0, rows_revealed=None, row_times=None, rows=None, card=True)
        kind: 'death' (p26) | 'pieces' (p39; Diodorus 26; temple lists '14, 16 or 42': design flags 'sixteen' as
        to verify) | 'eye' (p63) | 'leftout' (p79: PLACEHOLDER rows, pass rows=[(source, date, value), ...]).
        row_times: absolute times at which each row inks (rows ink when narrated); rows_revealed: draw only n rows.
        -> {'rows': [(y_top, y_bottom, t)], 'cols'}       VERSIONS = {kind: spec}
    score_strip(sk, t0=0, dur=1.5, n=0, y=SCORE_Y, note=False, note_t=None)
        a narrow paper band at the top of the frame: 'FOR HORUS', then n tally ticks inking one by one; note=True
        adds the italic 'never enforced' at the right end (at note_t). -> {'y', 'x0', 'gap', 'ticks': [x], 'band'}
    score_add(sk, k, t, y=SCORE_Y, dur=0.25)   tick number k (0-based) at time t (5th tick strikes through 4)
  Maps
    map_card(sk, view='egypt' | 'emed', t0=0, dur=5.0, labels=True, drift=False, marks=0, border=True, seed=3,
             marks_t0=None, marks_dur=None)
        'egypt': the Delta and the valley to Philae (portrait panel x 400-1520); labels Delta, Sais, Buto (Chemmis),
                 Heliopolis, Memphis/Saqqara, Abydos, Thebes, Philae, the seas, Nile.
        'emed':  the eastern Mediterranean, Delta to Byblos, Cyprus (and Crete's east end at the edge).
        labels True | False | tuple of keys.  drift=True: the chest's dotted BLUE drift line, Tanitic mouth to
        Byblos.  marks=14: fourteen ink marks spreading from the Delta (after the map; or call fourteen_marks); on
        'emed' only the marks inside the panel (the Delta ones) are drawn.
        -> {'proj', 'panel', 'pts': {place: (x, y)}, 'drift': Nx2 or None, 'marks': [(x, y, t)], 'times'}
    fourteen_marks(sk, t0, dur, view='egypt', proj=None) -> [(x, y, t)]   (proj from map_card's anchors)
    drift_line(sk, t0, dur, proj) -> Nx2
    Data (lon, lat), simplified by hand from known coordinates: MED_COAST, RED_SEA, CYPRUS, CRETE, NILE_MAIN,
    NILE_ROSETTA, NILE_DAMIETTA, NILE_NUBIA, DELTA_FIELDS, PLACES, FOURTEEN, DRIFT. Checked: Alexandria 29.92E
    31.20N, Rosetta mouth 30.37/31.47, Damietta mouth 31.84/31.52, Port Said 32.30/31.27, El Arish 33.80/31.13,
    Gaza 34.45/31.50, Haifa 34.99/32.82, Tyre 35.19/33.27, Beirut 35.50/33.90, Byblos 35.65/34.12, Tripoli 35.83/34.44,
    Suez 32.55/29.97, Ras Muhammad 34.25/27.73, Cape Andreas 34.59/35.69, Cape Gata 33.03/34.56, Cairo 31.24/30.04,
    Asyut 31.18/27.18, Luxor 32.64/25.70, Aswan 32.90/24.09 (from general reference knowledge; no page was fetched).
  Timelines
    timeline(sk, form='history' | 'story', t0=0, dur=6.0, keys=None, y=TL_Y)
        history: one long line, world x 160..TL_X1 (3900 px), dated marks, labels alternate above/below and step
                 to a second tier rather than overlap; marks ink as the line reaches them. The camera pans along:
                 anchors['x'][key] = mark x.  TL_X(year) (BCE negative), TL_MARKS, tl_mark(sk, key, t0).
        story:   one frame wide: six marks with ink emblems (STORY: reign crook+flail / chest / search kite / child /
                 trial balance / judge feather). story_emblem(sk, kind, x, y, s).
        -> {'x': {key: x}, 'y', 'labels': {key: box}, 'world_w'}
"""
import math
import numpy as np
import ink2
from ink2 import seg, poly, arc, ell, ellpoly, bez, quad, smooth, text_box
import cards as C
from cards import _t, _fit, _text, tw, fit_size, label, _rect, _close
from pal import OCHRE, SAND, SIENNA, UMBERW, PAPYRUS, OLIVE, SEA

CARD_RECT = C.CARD_RECT
TAG_BOX = (96, 936, 516, 1026)
TAG_W = 400
LEAD = C.LEAD

# =================================================================== layout check


def _text_items(items):
    return [it for it in items if it[0] == 't']


def layout_issues(sk, i0=0, tag=False, pad=2):
    """problems in the lettering added since item i0: overlapping text boxes, lettering inside TAG_BOX"""
    T = _text_items(sk.items[i0:])
    boxes = [(text_box(it[1]), it[1]['txt']) for it in T]
    out = []
    for i, (b, s) in enumerate(boxes):
        for b2, s2 in boxes[i + 1:]:
            if b[0] < b2[2] - pad and b2[0] < b[2] - pad and b[1] < b2[3] - pad and b2[1] < b[3] - pad:
                out.append('overlap: %r / %r' % (s, s2))
        inside = b[0] < TAG_BOX[2] and b[2] > TAG_BOX[0] and b[1] < TAG_BOX[3] and b[3] > TAG_BOX[1]
        if inside and not (tag and s in _TAGGED):
            out.append('in tag box: %r' % s)
    return out


_TAGGED = set()

# =================================================================== furniture


def blue_rule(sk, x, y, w=110, t0=None, dur=0.4, lw=3.0):
    """the card's one thin rule in the accent (Egyptian blue), centred on x"""
    return C.accent_rule(sk, x, y, w=w, t0=t0, dur=dur, lw=lw)


def _bud(cx, cy, s=1.0, ang=-0.45):
    """a closed lotus bud (pointed, plump), its base at the origin side; returns outline, petal line, sepals"""
    h, wd = 46 * s, 17 * s
    t = np.linspace(0, 1, 24)
    # right half from base to tip, then the left half back
    xr = wd * np.sin(np.pi * t ** 0.8) * (1 - 0.25 * t)
    yr = -h * t
    R = np.stack([xr, yr], 1)
    Lf = np.stack([-xr[::-1], yr[::-1]], 1)
    out = np.vstack([R, Lf[1:]])
    # the inner petals: two curves from the base meeting at the tip, the middle petal between them
    mid = (quad((-wd * 0.15, -h * 0.04), (-wd * 0.95, -h * 0.55), (0, -h * 0.97)),
           quad((wd * 0.15, -h * 0.04), (wd * 0.95, -h * 0.55), (0, -h * 0.97)))
    sep_r = quad((0, 0), (wd * 1.15, -h * 0.12), (wd * 0.85, -h * 0.42))
    sep_l = quad((0, 0), (-wd * 1.15, -h * 0.12), (-wd * 0.85, -h * 0.42))

    def place(P):
        return ink2.rot(np.asarray(P, float), (0, 0), ang) + (cx, cy)
    return place(out), [place(m) for m in mid], place(sep_r), place(sep_l)


def lotus_border(sk, rect=CARD_RECT, t0=0.0, dur=1.6, gap=12, inset=26, w=2.0, a=1.0):
    """plain double ruled border with a lotus bud on a curved stem at the lower-left corner; inks in from the bud"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    ox0, oy0, ox1, oy1 = rect[0] + inset, rect[1] + inset, rect[2] - inset, rect[3] - inset
    ix0, iy0, ix1, iy1 = ox0 + gap, oy0 + gap, ox1 - gap, oy1 - gap
    # the bud stands just inside the corner, leaning into the card; its stem curves down into the corner
    bx, by = ix0 + 44, iy1 - 30
    O, M, S1, S2 = _bud(bx, by, s=1.15, ang=0.5)
    sk.at(T0)
    sk.add(O, w=w * 0.95, a=a, wob=0.15, dur=0.22)
    for m in M:
        sk.add(m, w=w * 0.6, a=a * 0.85, wob=0.1, dur=0.06)
    sk.add(S1, w=w * 0.8, a=a, wob=0.1, dur=0.06)
    sk.add(S2, w=w * 0.8, a=a, wob=0.1, dur=0.06)
    stem = bez((bx, by), (bx - 6, by + 20), (ox0 + 10, oy1 - 4), (ox0, oy1))
    sk.add(stem, w=w * 0.9, a=a, wob=0.1, dur=0.1)
    tb = sk.t
    outer = np.vstack([seg((ox0, oy1), (ox1, oy1)), seg((ox1, oy1), (ox1, oy0))[1:], seg((ox1, oy0), (ox0, oy0))[1:],
                       seg((ox0, oy0), (ox0, oy1))[1:]])
    inner = np.vstack([seg((ix0 + 30, iy1), (ix1, iy1)), seg((ix1, iy1), (ix1, iy0))[1:],
                       seg((ix1, iy0), (ix0, iy0))[1:], seg((ix0, iy0), (ix0, iy1 - 66))[1:]])
    d = 1.0
    sk.items.append(('s', sk.wobble(outer, 0.3), w, a, sk.layer, tb, d))
    sk.items.append(('s', sk.wobble(inner, 0.3), w * 0.6, a * 0.85, sk.layer, tb + 0.12, d))
    sk.t = tb + d + 0.12
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(outer=(ox0, oy0, ox1, oy1), inner=(ix0, iy0, ix1, iy1), bud=(bx, by - 20), corner=(ox0, oy1))


def _pre(sk, i0, i1):
    """items i0..i1 are present from the shot's first frame"""
    for k in range(i0, i1):
        sk.items[k] = sk.items[k][:-2] + (-1.0, 0.0)


TAGS = {'PLU': 'PLUTARCH, c. 100 CE', 'PT': 'PYRAMID TEXTS, c. 2350 BCE', 'HYMN': 'HYMN TO OSIRIS, c. 1450 BCE',
        'HDT': 'HERODOTUS, c. 430 BCE', 'CB': 'PAPYRUS CHESTER BEATTY I, c. 1147 BCE',
        'BD': 'BOOK OF THE DEAD, c. 1250 BCE'}


def ink_tag(sk, text, t0=None, x=104, y=1000, rule=True, dur=0.04, a=1.0):
    """the source tag: small spaced capitals ('c.' stays lower case), lower left, appearing whole at once.
    text: a TAGS key or a string. Changes only on a cut (start a new tag in the next shot)."""
    txt = TAGS.get(text, text)
    T = txt.upper().replace('C. ', 'c. ')
    T0 = _t(sk, t0)
    size, k = 36, 0.12
    while size > 30 and tw(T, size, 'serif', size * k) > TAG_W:
        size -= 1
    lines = [(T, y)]
    if tw(T, size, 'serif', size * k) > TAG_W and ', ' in T:     # too long for one line: name / date, two lines
        a_, b_ = T.rsplit(', ', 1)
        size = 36
        while size > 30 and tw(a_, size, 'serif', size * k) > TAG_W:
            size -= 1
        lines = [(a_, y - 22), (b_, y + 16)]
        rule = False
    while k > 0.02 and max(tw(l, size, 'serif', size * k) for l, _ in lines) > TAG_W:
        k -= 0.02
    if rule:
        sk.items.append(('s', seg((x, y - 34), (x + 54, y - 34)), 1.5, 0.9 * a, math.floor(sk.layer) + 0.949, T0, dur))
    L = sk.layer
    sk.on(math.floor(L) + 0.5 + 0.449)
    bs = []
    for l, yy in lines:   # dur 0.04 = one frame: the engine's left-to-right wipe never shows
        pay = dict(txt=l, x=x, y=yy, size=size, font='serif', anchor='lm', red=False, track=size * k)
        sk.items.append(('t', pay, a, sk.layer, T0, dur))
        bs.append(text_box(pay))
        _TAGGED.add(l)
    # Astra fix (Dec 23): a clear strip of paper under the tag, so legs, rules and borders never run through it
    x0_, y0_ = min(q[0] for q in bs) - 16, min(q[1] for q in bs) - 10
    x1_, y1_ = max(q[2] for q in bs) + 16, max(q[3] for q in bs) + 10
    if rule:
        y0_ = min(y0_, y - 44)
        x0_ = min(x0_, x - 16)
    patch = ellpoly((x0_ + x1_) / 2, (y0_ + y1_) / 2, (x1_ - x0_) / 2 + 10, (y1_ - y0_) / 2 + 8, 40)
    patch = np.clip(patch, [x0_ - 6, y0_ - 4], [x1_ + 6, y1_ + 4])     # a rounded strip, not an oval
    sk.items.append(('f', patch, 0.85 * a, math.floor(L) + 0.5 + 0.44, T0, dur))
    sk.on(L)
    sk.t = T0 + dur
    b = (min(q[0] for q in bs), min(q[1] for q in bs), max(q[2] for q in bs), max(q[3] for q in bs))
    return dict(box=b, size=size, txt=T, lines=len(lines))


# =================================================================== chapter cards
CHAPTERS = {'I': 'The King of the Black Land', 'II': 'The Chest', 'III': 'The Pillar at Byblos',
            'IV': 'The Child in the Marsh', 'V': 'Eighty Years in Court', 'VI': 'The Judge of the Dead'}


def chapter_card(sk, numeral, title, t0=0.0, dur=2.8, rect=CARD_RECT, border_pre=False):
    """Roman numeral, blue rule, title in spaced capitals, inside the lotus border.
    border_pre=True: the border is there from the first frame; only the lettering inks in."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    ny, ry, ty = 440, 512, 600
    T = title.upper()
    size = fit_size(T, 70, 1440, 'serif', 0.16)
    if border_pre:
        B = lotus_border(sk, rect, T0, 0.5)
        _pre(sk, i0, len(sk.items))
        i1 = len(sk.items)
        sk.at(T0)
        _text(sk, numeral, 960, ny, size=66, font='serif', track=10, dur=0.2 + 0.06 * len(numeral))
        blue_rule(sk, 960, ry, t0=T0 + dur * 0.22, dur=0.3)
        sk.at(T0 + dur * 0.32)
        _text(sk, T, 960, ty, size=size, font='serif', track=size * 0.16, dur=dur * 0.45)
        _fit(sk, i1, T0, dur, stretch=False)
    else:
        B = lotus_border(sk, rect, T0, dur * 0.6)
        sk.at(T0 + LEAD + 0.2)
        _text(sk, numeral, 960, ny, size=66, font='serif', track=10, dur=0.25 + 0.08 * len(numeral))
        blue_rule(sk, 960, ry, t0=T0 + LEAD + 0.55, dur=0.35)
        sk.at(T0 + LEAD + 0.75)
        _text(sk, T, 960, ty, size=size, font='serif', track=size * 0.16, dur=min(dur * 0.38, 1.1))
        _fit(sk, i0, T0, dur, stretch=False)
    return dict(inner=B['inner'], numeral_y=ny, rule_y=ry, title_y=ty, bud=B['bud'])


def chapter_shot(start, end, numeral, title=None, seed=5, border_pre=False):
    """a myth.Shot for a chapter card (4 s): border from the bud, numeral, blue rule, title; slow push-in"""
    import myth
    title = title or CHAPTERS[numeral]

    def draw(S):
        if border_pre:
            chapter_card(S.sk, numeral, title, t0=0.1, dur=1.9, border_pre=True)
        else:
            chapter_card(S.sk, numeral, title, t0=0.0, dur=2.8)
        S.cam = C.card_cam(S.dur)
        S.night = 0.0

    sh = myth.Shot(start, draw, name=f'chapter {numeral}', seed=seed)
    if end is not None:
        sh.end = end
    return sh


# =================================================================== quote cards
TR_PLU = 'trans. Babbitt, 1936'
TR_BR = 'trans. Breasted, 1912'
TR_HY = 'trans. Budge, 1912'
TR_BD = 'trans. Budge'
TR_HDT = 'trans. Macaulay, 1890'

# copied exactly from design 2b (a selection; key = Q number). lines: one string or a list (our line breaks)
QUOTES = {
    'Q1': ('Here follows the story related in the briefest possible words', 'Plutarch, Isis and Osiris 12', TR_PLU),
    'Q2': ('This he did by showing them the fruits of cultivation, by giving them laws, and by teaching them to '
           'honour the gods.', 'Plutarch, Isis and Osiris 13', TR_PLU),
    'Q3': ('formed a group of conspirators seventy-two in number', 'Plutarch, Isis and Osiris 13', TR_PLU),
    'Q6': ('the waves had gently set it down in the midst of a clump of heather', 'Plutarch, Isis and Osiris 15',
           TR_PLU),
    'Q8': ('Recognizing the body he divided it into fourteen parts', 'Plutarch, Isis and Osiris 18', TR_PLU),
    'Q14': ('his brother Set felled him to the earth in Nedyt', 'Pyramid Texts §1256', TR_BR),
    'Q18': ('Osiris was drowned in his new water', 'Shabaka Stone', TR_BR),
    'Q19': (['Isis the magician avenged her brother.', 'She went about seeking for him untiringly.'],
            'Great Hymn to Osiris', TR_HY),
    'Q24': ('The heart of Osiris hath in very truth been weighed, and his Heart-soul hath borne testimony on his '
            'behalf;', 'Book of the Dead (Papyrus of Ani)', TR_BD),
    'Q25': ('The devourer Am-mit shall not be permitted to prevail over him.', 'Book of the Dead (Papyrus of Ani)',
            TR_BD),
    'Q26': ('Also at Saïs there is the burial-place of him whom I account it not pious to name in connexion with '
            'such a matter,', 'Herodotus 2.170', TR_HDT),
}


def quote_card(sk, lines, ref, translator=TR_PLU, t0=0.0, dur=4.0, highlight=None, size=70, cy=470, quotes=True,
               rect=CARD_RECT, border=True):
    """an English quotation, italic and centred, in the lotus border; reference and translator lower right with the
    blue rule under them. highlight: a word to underline in ink."""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if border:
        lotus_border(sk, rect, T0, dur * 0.3)
    size = max(size, C.Q_MIN)
    maxw = 1480
    L = C._wrap_lines(C._quote_lines(lines, quotes), size, maxw)
    mw = maxw
    while len(L) > 1 and ' ' not in L[-1].strip() and mw > 1000:   # no lone last word: rebalance the lines
        mw -= 60
        L = C._wrap_lines(C._quote_lines(lines, quotes), size, mw)
    size = max(C.Q_MIN, min(fit_size(l, size, maxw, 'serif_i') for l in L))
    lh = size * 1.36
    cy = min(cy, 780 - (len(L) - 1) * lh / 2)
    y0 = cy - lh * (len(L) - 1) / 2
    out, hl = [], None
    sk.at(T0 + LEAD + 0.2)
    budget = dur * 0.4
    tot = sum(len(l) for l in L)
    for k, l in enumerate(L):
        y = y0 + k * lh
        _text(sk, l, 960, y, size=size, font='serif_i', dur=budget * len(l) / tot, adv=1.0)
        b = text_box(dict(txt=l, x=960, y=y, size=size, font='serif_i', anchor='mm', track=0))
        out.append((b[0], y, b[2]))
        if highlight and hl is None and highlight in l:
            i = l.index(highlight)
            xa = b[0] + tw(l[:i], size, 'serif_i')
            hl = (xa, xa + tw(highlight, size, 'serif_i'), y + size * 0.42)
    if hl:
        sk.add(seg((hl[0] - 2, hl[2]), (hl[1] + 2, hl[2] + 1.5)), w=2.6, dur=0.4, wob=0.3)
    sk.at(T0 + dur * 0.72)
    xr, yb = 1760, 900
    yref = yb - (50 if translator else 0)
    _text(sk, ref, xr, yref, size=C.REF_SIZE, font='serif_i', anchor='rm', a=0.95)
    if translator:
        _text(sk, translator, xr, yb, size=C.SUB_MIN, font='serif_i', anchor='rm', a=0.9)
    wref = max(tw(ref, C.REF_SIZE, 'serif_i'), tw(translator or '', C.SUB_MIN, 'serif_i'))
    blue_rule(sk, xr - min(110, wref) / 2, yb + 36, w=min(110, wref), dur=0.3, lw=2.8)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(lines=out, highlight=hl, ref_xy=(xr, yref), rule_y=yb + 36)


def quote_from_key(sk, key, t0=0.0, dur=4.0, **kw):
    lines, ref, tr = QUOTES[key]
    return quote_card(sk, lines, ref, tr, t0=t0, dur=dur, **kw)


# =================================================================== word card, cross-link
def word_card(sk, t0=0.0, dur=3.0, ref='Papyrus Chester Beatty I', border=True):
    """CATTLE = OFFICE: one Egyptian word, two meanings (English only)"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if border:
        lotus_border(sk, CARD_RECT, T0, dur * 0.3)
    sz = 96
    trk = sz * 0.14
    wl, wr = tw('CATTLE', sz, 'serif', trk), tw('OFFICE', sz, 'serif', trk)
    sk.at(T0 + LEAD + 0.2)
    _text(sk, 'CATTLE', 960 - 70, 450, size=sz, anchor='rm', track=trk, dur=0.35)
    _text(sk, '=', 960, 446, size=sz, dur=0.1)
    _text(sk, 'OFFICE', 960 + 70, 450, size=sz, anchor='lm', track=trk, dur=0.35)
    sk.at(sk.t + 0.25)
    _text(sk, 'one Egyptian word, two meanings', 960, 590, size=50, font='serif_i', dur=0.45)
    sk.at(T0 + dur * 0.75)
    _text(sk, ref, 1760, 900, size=C.REF_SIZE, font='serif_i', anchor='rm', a=0.95)
    blue_rule(sk, 1760 - 55, 936, w=110, dur=0.3, lw=2.8)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(cattle=(960 - 70 - wl / 2, 450), office=(960 + 70 + wr / 2, 450), gloss_y=590)


def crosslink_card(sk, t0=0.0, dur=3.0, text='Demeter at Eleusis: see Persephone and Hades', border=True):
    """a cross-link to an earlier film: 'A: see B' -> A large italic, a blue rule, B in small capitals"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if border:
        lotus_border(sk, CARD_RECT, T0, dur * 0.3)
    a, _, b = text.partition(':')
    a, b = a.strip(), b.strip()
    sa = fit_size(a, 80, 1400, 'serif_i')
    sk.at(T0 + LEAD + 0.2)
    _text(sk, a, 960, 450, size=sa, font='serif_i', dur=0.5)
    blue_rule(sk, 960, 530, w=110, dur=0.3)
    if b:
        sb = fit_size(b.upper(), 50, 1400, 'serif', 0.16)
        label(sk, b, 960, 610, size=sb, dur=0.4)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(a_y=450, rule_y=530, b_y=610)


# =================================================================== family tree
def family_tree(sk, t0=0.0, dur=5.0, card=True):
    """GEB + NUT over OSIRIS, ISIS, SET, NEPHTHYS; OSIRIS + ISIS over HORUS (small capitals, ink lines)"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if card:
        lotus_border(sk, CARD_RECT, T0, dur * 0.25)
    sz = 52
    pos = {'geb': (900, 250), 'nut': (1020, 250), 'osiris': (440, 520), 'isis': (800, 520), 'set': (1140, 520),
           'nephthys': (1480, 520), 'horus': (620, 790)}
    sk.at(T0 + LEAD + 0.2)
    label(sk, 'Geb', pos['geb'][0] - 20, 250, size=sz, anchor='rm')
    _text(sk, '+', 960, 247, size=48)
    label(sk, 'Nut', pos['nut'][0] + 20, 250, size=sz, anchor='lm')
    yb = 400
    sk.add(seg((960, 292), (960, yb)), w=1.9, dur=0.2)
    sk.add(seg((440, yb), (1480, yb)), w=1.9, dur=0.35)
    for k in ('osiris', 'isis', 'set', 'nephthys'):
        sk.add(seg((pos[k][0], yb), (pos[k][0], pos[k][1] - 44)), w=1.9, dur=0.1)
    for k in ('osiris', 'isis', 'set', 'nephthys'):
        label(sk, k, *pos[k], size=sz)
    # Osiris + Isis: a joining line under both names, a drop to Horus
    yj = 600
    sk.add(poly((440, 566), (440, yj), (800, yj), (800, 566)), w=1.9, dur=0.3)
    _text(sk, '+', 620, yj - 30, size=44)
    sk.add(seg((620, yj), (620, pos['horus'][1] - 46)), w=1.9, dur=0.2)
    label(sk, 'Horus', *pos['horus'], size=sz)
    blue_rule(sk, 960, 900, dur=0.3)
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(pos=pos)


# =================================================================== versions tables
VERSIONS = {
    'death': dict(title='How he dies', head=('source', 'says'),
                  rows=[('Pyramid Texts', 'c. 2350 BCE', '“felled”'), ('Shabaka Stone', 'c. 710 BCE copy', '“drowned”'),
                        ('Plutarch', 'c. 100 CE', 'the chest')]),
    'pieces': dict(title='How many pieces', head=('source', 'pieces'),
                   rows=[('Plutarch', 'c. 100 CE', '14'), ('Diodorus', 'c. 50 BCE', '26'),
                         ('Egyptian temple lists', '', '14, 16 or 42')]),   # design flags 'sixteen': verify or drop
    'eye': dict(title='Who heals the eye', head=('source', 'healer'),
                rows=[('Pyramid Texts', 'the older texts', 'Thoth'), ('Chester Beatty I', 'the Contendings', 'Hathor')]),
    # PLACEHOLDER (p79 not written yet): pass rows=[(source, date, what it leaves out), ...]
    'leftout': dict(title='Who leaves out what', head=('source', 'leaves out'),
                    rows=[('Pyramid Texts', 'c. 2350 BCE', '[placeholder]'), ('Herodotus', 'c. 430 BCE', '[placeholder]'),
                          ('Plutarch', 'c. 100 CE', '[placeholder]')]),
}


def versions_table(sk, kind='death', t0=0.0, dur=5.0, rows_revealed=None, row_times=None, rows=None, card=True,
                   title=None, head=None):
    """a ruled table filled row by row (source and date | what it says). row_times: absolute times for each row."""
    spec = dict(VERSIONS[kind])
    if rows is not None:
        spec['rows'] = list(rows)
    R = spec['rows']
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if card:
        lotus_border(sk, CARD_RECT, T0, min(1.2, dur * 0.25))
    n = len(R) if rows_revealed is None else max(0, min(len(R), rows_revealed))
    cols = (260, 1000, 1660)
    rh = 140
    ht = 360 + (40 if len(R) < 3 else 0)
    sk.at(T0 + LEAD + 0.2)
    label(sk, title or spec['title'], 960, 190, size=50)
    blue_rule(sk, 960, 246, dur=0.3)
    for x, txt in zip((cols[0] + 20, cols[1] + 40), head or spec['head']):
        label(sk, txt, x, ht - 36, size=C.LBL_MIN, anchor='lm', a=0.8)
    sk.add(seg((cols[0], ht), (cols[2], ht)), w=2.2, dur=0.35)
    t_head = sk.t
    sk.items.append(('s', sk.wobble(seg((cols[1], ht - 64), (cols[1], ht + len(R) * rh)), 0.2), 1.2, 0.6, sk.layer,
                     t_head, 0.3))
    if row_times is None:
        per = (dur * 0.72) / max(1, n)
        row_times = [T0 + dur * 0.24 + per * k for k in range(n)]
    out = []
    for k in range(n):
        src, date, val = R[k]
        ya, yb = ht + k * rh, ht + (k + 1) * rh
        ym = (ya + yb) / 2
        tt = row_times[k]
        sk.at(tt)
        _text(sk, src, cols[0] + 20, ym - (20 if date else 0), size=50, anchor='lm', dur=0.25)
        if date:
            _text(sk, date, cols[0] + 22, ym + 34, size=C.SUB_MIN, font='serif_i', anchor='lm', a=0.85)
        vs = fit_size(val, 58, cols[2] - cols[1] - 70, 'serif_i')
        _text(sk, val, cols[1] + 40, ym, size=vs, font='serif_i', anchor='lm', dur=0.3)
        sk.add(seg((cols[0], yb), (cols[2], yb)), w=1.2, a=0.6, dur=0.2)
        out.append((ya, yb, tt))
    if row_times is not None and n and max(row_times[:n]) > T0 + dur:
        pass   # explicit row times past t0 + dur are the caller's choice: no squeeze of the narrated rows
    else:
        _fit(sk, i0, T0, dur, stretch=False)
    return dict(rows=out, cols=cols, head_y=ht)


# =================================================================== score strip
SCORE_Y = 120
SCORE_X0, SCORE_GAP = 720, 46


def score_strip(sk, t0=0.0, dur=1.5, n=0, y=SCORE_Y, note=False, note_t=None, x0=300, x1=1620):
    """a narrow paper band near the top of the frame tallying the court's rulings for Horus"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    h = 84
    band = (x0, y - h / 2, x1, y + h / 2)
    sk.occ(_rect(*band), dur=0.2)
    sk.add(seg((x0, band[1]), (x1, band[1])), w=1.6, a=0.9, wob=0.2, dur=0.3)
    sk.add(seg((x0, band[3]), (x1, band[3])), w=1.6, a=0.9, wob=0.2, dur=0.3)
    label(sk, 'for Horus', x0 + 30, y, size=C.LBL_MIN, anchor='lm')
    ticks = []
    for k in range(n):
        sk.at(T0 + 0.5 + (dur - 0.8) * k / max(1, n))
        ticks.append(score_add(sk, k, sk.t, y=y))
    if note:
        sk.at(note_t if note_t is not None else T0 + dur * 0.85)
        _text(sk, 'never enforced', x1 - 30, y, size=C.SUB_MIN + 4, font='serif_i', anchor='rm', a=0.9)
    if note_t is None or note_t <= T0 + dur:
        _fit(sk, i0, T0, dur, stretch=False)
    return dict(y=y, x0=SCORE_X0, gap=SCORE_GAP, ticks=ticks, band=band)


def score_add(sk, k, t, y=SCORE_Y, dur=0.25):
    """tick k (0-based) at time t: four upright strokes, the fifth strikes through them; groups spaced"""
    g, r = divmod(k, 5)
    xg = SCORE_X0 + g * (4 * SCORE_GAP * 0.5 + 70)
    if r < 4:
        x = xg + r * SCORE_GAP * 0.5
        P = seg((x, y - 26), (x + 2, y + 26))
    else:
        x = xg + 1.5 * SCORE_GAP * 0.5
        P = seg((xg - 12, y + 18), (xg + 3 * SCORE_GAP * 0.5 + 12, y - 18))
    sk.items.append(('s', sk.wobble(P, 0.3), 3.0, 1.0, sk.layer, t, dur))
    return x


# =================================================================== maps: data (lon, lat), simplified by hand
# The Mediterranean seen from the south: Libya > Egypt > Sinai > the Levant > Turkey, as one coast (west to east, then
# north, then west along Turkey); closed far outside every view so the sea is one polygon.
MED_COAST = [
    (22.64, 32.77), (23.20, 32.35), (23.96, 32.08), (24.60, 31.98), (25.09, 31.76), (25.16, 31.57),
    (25.92, 31.61), (26.60, 31.47), (27.24, 31.36), (27.95, 31.23), (28.45, 31.07), (28.95, 30.85), (29.45, 30.93),
    (29.92, 31.20), (30.07, 31.32), (30.22, 31.36), (30.37, 31.47), (30.60, 31.52), (30.90, 31.58), (31.10, 31.60),
    (31.45, 31.52), (31.70, 31.50), (31.84, 31.52), (31.95, 31.47), (32.05, 31.40), (32.30, 31.27), (32.60, 31.10),
    (32.90, 31.10), (33.20, 31.15), (33.50, 31.12), (33.80, 31.13), (34.24, 31.30), (34.45, 31.50), (34.55, 31.67),
    (34.76, 32.08), (34.85, 32.33), (34.89, 32.50), (34.96, 32.83), (35.04, 32.80), (35.07, 32.93), (35.10, 33.09),
    (35.19, 33.27), (35.37, 33.56), (35.47, 33.90), (35.60, 33.98), (35.65, 34.12), (35.66, 34.26), (35.82, 34.45),
    (35.97, 34.63), (35.88, 34.89), (35.93, 35.18), (35.78, 35.52), (35.85, 35.85), (35.93, 36.08), (36.17, 36.58),
    (35.80, 36.75), (34.63, 36.80), (33.93, 36.37), (33.30, 36.15), (32.80, 36.02), (32.00, 36.54), (31.30, 36.80),
    (30.70, 36.88), (30.30, 36.30), (29.60, 36.20), (28.90, 36.70), (27.50, 36.90),
]
MED_CLOSE = [(26.0, 38.0), (15.0, 38.0), (15.0, 32.9)]
CYPRUS = [(34.59, 35.69), (34.10, 35.48), (33.70, 35.38), (33.32, 35.34), (32.93, 35.40), (32.90, 35.20), (32.62, 35.17),
          (32.42, 35.04), (32.28, 35.08), (32.31, 34.95), (32.40, 34.75), (32.62, 34.66), (32.95, 34.66), (33.02, 34.56),
          (33.15, 34.70), (33.60, 34.82), (33.64, 34.92), (34.08, 34.96), (33.95, 35.12), (34.00, 35.30), (34.35, 35.55)]
CRETE = [(23.53, 35.28), (23.60, 35.60), (24.02, 35.52), (24.47, 35.37), (25.13, 35.34), (25.72, 35.30),
         (26.31, 35.31), (26.30, 35.00), (25.74, 35.00), (24.75, 34.93), (24.00, 35.10), (23.55, 35.20)]
# the Red Sea with the Gulfs of Suez and Aqaba: Egypt's coast south from Suez, across far south, the Saudi coast north to
# Aqaba, the Gulf of Aqaba down its west (Sinai) side to Ras Muhammad, up the Gulf of Suez's east side to Suez
RED_SEA = [
    (32.55, 29.97), (32.40, 29.60), (32.60, 29.30), (32.75, 28.95), (33.20, 28.50), (33.55, 27.95), (33.83, 27.25),
    (33.94, 26.75), (34.28, 26.10), (34.89, 25.07), (35.25, 24.45), (35.48, 23.95), (35.70, 23.20), (36.20, 22.00),
    (39.00, 21.50), (38.50, 23.60), (38.06, 24.09), (37.27, 25.05), (36.45, 26.24), (35.69, 27.35), (35.20, 27.90),
    (34.60, 27.95), (34.78, 28.60), (34.94, 29.29), (35.00, 29.53), (34.90, 29.49), (34.66, 29.03), (34.52, 28.50),
    (34.33, 27.91), (34.25, 27.73), (33.95, 27.95), (33.61, 28.24), (33.10, 29.03), (32.70, 29.59), (32.62, 29.92),
]
# the Nile, Aswan (First Cataract) to the Delta apex, then the two branches; Nubia south of Aswan drawn thinner
NILE_MAIN = [(32.89, 24.09), (32.95, 24.47), (32.87, 24.98), (32.55, 25.29), (32.60, 25.55), (32.64, 25.70),
             (32.76, 25.91), (32.72, 26.16), (32.45, 26.12), (32.24, 26.05), (32.00, 26.23), (31.70, 26.56),
             (31.50, 26.77), (31.25, 27.05), (31.18, 27.18), (30.97, 27.31), (30.84, 27.73), (30.75, 28.10),
             (30.84, 28.65), (31.10, 29.07), (31.25, 29.50), (31.30, 29.85), (31.23, 30.05), (31.13, 30.19)]
NILE_ROSETTA = [(31.13, 30.19), (31.02, 30.40), (30.95, 30.60), (30.82, 30.82), (30.77, 30.97), (30.65, 31.13),
                (30.52, 31.28), (30.42, 31.40), (30.37, 31.47)]
NILE_DAMIETTA = [(31.13, 30.19), (31.18, 30.47), (31.25, 30.72), (31.38, 31.04), (31.55, 31.25), (31.72, 31.33),
                 (31.81, 31.42), (31.84, 31.52)]
NILE_NUBIA = [(32.89, 24.09), (32.88, 23.80), (32.75, 23.40), (32.50, 22.90), (32.30, 22.40)]
DELTA_FIELDS = [(31.13, 30.10), (30.70, 30.50), (30.35, 30.85), (30.10, 31.12), (30.07, 31.32), (30.37, 31.47),
                (31.10, 31.60), (31.84, 31.52), (32.20, 31.30), (32.10, 30.90), (31.65, 30.45), (31.30, 30.15)]
PLACES = {
    'sais': (30.77, 30.97), 'buto': (30.73, 31.20), 'heliopolis': (31.31, 30.13), 'memphis': (31.25, 29.85),
    'abydos': (31.92, 26.18), 'thebes': (32.64, 25.70), 'philae': (32.88, 24.02), 'aswan': (32.90, 24.09),
    'byblos': (35.65, 34.12), 'tyre': (35.19, 33.27), 'tanitic': (32.05, 31.40), 'alexandria': (29.92, 31.20),
    'cairo': (31.24, 30.04), 'apex': (31.13, 30.19),
}
# the chest's drift: out of the Tanitic mouth, along the coast of Sinai and Canaan, offshore, to Byblos
DRIFT = [(32.05, 31.40), (32.30, 31.60), (32.90, 31.62), (33.50, 31.55), (34.10, 31.66), (34.42, 32.05), (34.62, 32.60),
         (34.80, 33.05), (35.02, 33.45), (35.28, 33.85), (35.48, 34.08), (35.62, 34.12)]
# fourteen towns (later 'tombs of Osiris' all over the land), from the Delta outward
FOURTEEN = [(31.25, 30.91), (31.52, 30.96), (30.77, 30.97), (31.19, 30.47), (31.00, 30.33), (31.25, 29.85),
            (30.94, 29.08), (30.80, 27.78), (31.18, 27.18), (31.75, 26.56), (31.92, 26.18), (32.64, 25.70),
            (32.87, 24.98), (32.88, 24.02)]


class _Proj:
    """equirectangular (cos of the mid latitude), the lon range widened to fill the panel"""

    def __init__(self, lonc, lat0, lat1, panel):
        self.panel = panel
        px0, py0, px1, py1 = panel
        self.cl = math.cos(math.radians((lat0 + lat1) / 2))
        self.k = (py1 - py0) / (lat1 - lat0)
        self.lat1 = lat1
        self.lonc = lonc
        self.xc = (px0 + px1) / 2

    def __call__(self, lon, lat):
        return (self.xc + (lon - self.lonc) * self.cl * self.k, self.panel[1] + (self.lat1 - lat) * self.k)

    def P(self, pts):
        return np.array([self(a, b) for a, b in pts], float)


VIEWS = {
    'egypt': dict(lonc=31.6, lat0=23.3, lat1=32.9, panel=(400, 92, 1520, 988), title='Egypt'),
    'emed': dict(lonc=31.2, lat0=29.6, lat1=36.1, panel=(150, 135, 1770, 945), title='The eastern Mediterranean'),
}


def _rough(P, rng, amt=0.9):
    """a light hand tremor on a coast (screen px), keeps its shape"""
    P = C._resample(P, 4.0)
    n = len(P)
    k = max(3, n // 5)
    off = rng.normal(0, amt, (k, 2))
    u = np.linspace(0, 1, n)
    xs = np.linspace(0, 1, k)
    return P + np.stack([np.interp(u, xs, off[:, 0]), np.interp(u, xs, off[:, 1])], 1)


def _water_lines(water, land, panel, rng, sp=8.5, gap=6.0):
    px0, py0, px1, py1 = panel
    out = []
    y = py0 + sp * 0.6
    while y < py1 - 2:
        wiv = C._land_intervals(water, y)
        liv = C._land_intervals(land, y) if land else []
        for a, b in wiv:
            a, b = max(a, px0 + 3), min(b, px1 - 3)
            segs = [(a + gap, b - gap)]
            for la, lb in liv:
                nxt = []
                for sa, sb in segs:
                    if lb + gap <= sa or la - gap >= sb:
                        nxt.append((sa, sb))
                        continue
                    if la - gap > sa:
                        nxt.append((sa, la - gap))
                    if lb + gap < sb:
                        nxt.append((lb + gap, sb))
                segs = nxt
            for sa, sb in segs:
                xa = sa
                while xa < sb - 6:
                    xb = min(sb, xa + rng.uniform(70, 260))
                    if xb - xa > 5:
                        out.append(np.array([(xa, y + rng.normal(0, 0.3)), (xb, y + rng.normal(0, 0.3))]))
                    xa = xb + rng.uniform(5, 16)
        y += sp
    return out


def _clip(P, panel):
    return C._clip_line_rect(np.asarray(P, float), panel)


def _strip(P, hw):
    """a band of half-width hw (px) along polyline P, as a polygon"""
    P = C._resample(P, 6.0)
    d = np.gradient(P, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1) / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9)
    return np.vstack([P + nrm * hw, (P - nrm * hw)[::-1]])


# label specs per view: key, text, place key or (lon, lat), dx, dy (px from the point), anchor, caps, size, dot
_LABELS = {
    'egypt': [
        ('delta', 'Delta', (31.12, 30.80), 0, 0, 'mm', False, 46, False),
        ('buto', 'Buto', 'buto', -26, -8, 'rm', True, 42, True),   # Astra fix (Dec 23): Chemmis is an island by Buto, not Buto
        ('sais', 'Sais', 'sais', -30, 26, 'rm', True, 42, True),
        ('heliopolis', 'Heliopolis', 'heliopolis', 30, -22, 'lm', True, 42, True),
        ('memphis', 'Memphis, Saqqara', 'memphis', -28, 26, 'rm', True, 42, True),
        ('abydos', 'Abydos', 'abydos', -28, 0, 'rm', True, 42, True),
        ('thebes', 'Thebes', 'thebes', 30, 0, 'lm', True, 42, True),
        ('philae', 'Philae', 'philae', 28, 4, 'lm', True, 42, True),
        ('nile', 'Nile', (30.62, 28.35), -18, 0, 'rm', False, 44, False),
        ('med', 'Mediterranean Sea', (32.6, 32.45), 0, 0, 'mm', False, 44, False),
        ('red', 'Red Sea', (35.55, 25.2), 0, 0, 'mm', False, 44, False),
    ],
    'emed': [
        ('delta', 'Nile Delta', (30.55, 30.5), 0, 0, 'mm', True, 42, False),
        ('egypt', 'Egypt', (28.3, 30.0), 0, 0, 'mm', True, 46, False),
        ('byblos', 'Byblos', 'byblos', 30, 0, 'lm', True, 46, True),
        ('tanitic', 'Tanitic mouth', 'tanitic', 22, 40, 'lm', False, 40, True),
        ('cyprus', 'Cyprus', (33.15, 35.05), 0, 0, 'mm', True, 42, False),
        ('med', 'Mediterranean Sea', (29.8, 33.4), 0, 0, 'mm', False, 48, False),
    ],
}


def drift_line(sk, t0, dur, proj):
    """the chest's drift, Tanitic mouth to Byblos: a dotted line in the accent (it is the chest on the water)"""
    sk.at(t0)
    P = smooth(*proj.P(DRIFT))
    C._dotted(sk, P, red=True, dash=12, gap=9, w=3.2, dur=dur)
    return P


def fourteen_marks(sk, t0, dur, view='egypt', proj=None, n=14):
    """fourteen small ink marks spreading from the Delta (nearest first): the dividing, stated, never shown"""
    pr = proj or _Proj(**{k: v for k, v in VIEWS[view].items() if k != 'title'})
    c = np.array(pr(*PLACES['apex'])) + (0, -40)
    px0, py0, px1, py1 = pr.panel
    pts = [np.array(pr(*q)) for q in FOURTEEN[:n]]
    pts = [p for p in pts if px0 + 10 < p[0] < px1 - 10 and py0 + 10 < p[1] < py1 - 10]   # only those in view
    order = sorted(range(len(pts)), key=lambda i: np.hypot(*(pts[i] - c)))
    s = 1.0 if view == 'egypt' else 0.8
    out = []
    for j, i in enumerate(order):
        x, y = pts[i]
        t = t0 + dur * j / len(pts)
        r = 7 * s
        sk.items.append(('k', np.array([(x, y - r * 1.3), (x + r, y), (x, y + r * 1.3), (x - r, y)]), 1.0, sk.layer + 0.4,
                         t, 0.15))
        sk.items.append(('s', ell(x, y, r * 1.9, r * 1.9, 210, 12), 1.3, 0.8, sk.layer + 0.4, t + 0.05, 0.2))
        out.append((x, y, t))
    sk.t = t0 + dur
    return out


def map_card(sk, view='egypt', t0=0.0, dur=5.0, labels=True, drift=False, marks=0, border=True, seed=3,
             marks_t0=None, marks_dur=None, drift_t0=None, drift_dur=None):
    """an inked map in the lotus border: coasts, sea in thin horizontal strokes, desert sand wash, the Nile with
    its olive-grey valley, labels on paper halos; optional blue drift line and fourteen marks"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    rng = np.random.default_rng(seed)
    V = VIEWS[view]
    pr = _Proj(V['lonc'], V['lat0'], V['lat1'], V['panel'])
    panel = V['panel']
    px0, py0, px1, py1 = panel
    L = sk.layer
    if border:
        lotus_border(sk, CARD_RECT, T0, dur * 0.22)
    sk.at(T0 + 0.05)
    sk.add(_close(_rect(px0 - 7, py0 - 7, px1 + 7, py1 + 7)), w=1.1, a=0.8, wob=0.2, dur=dur * 0.1)
    sk.add(_close(_rect(px0, py0, px1, py1)), w=1.8, a=0.95, wob=0.2, dur=dur * 0.1)
    med = pr.P(MED_COAST + MED_CLOSE)
    red = pr.P(RED_SEA)
    isl = [pr.P(CYPRUS), pr.P(CRETE)]
    # coasts first (big to small), then rivers
    tc = T0 + min(dur * 0.12, 0.35)
    t_coast = dur * 0.30
    pieces = []
    for P, w in ((pr.P(MED_COAST), 2.3), (red, 2.0), (isl[0], 2.0), (isl[1], 1.8)):
        Q = np.vstack([P, P[:1]]) if len(P) < 40 else P     # islands and the Red Sea are closed rings
        for S in _clip(_rough(Q, rng), panel):
            pieces.append((S, w))
    tot = sum(ink2.plen(S) for S, _ in pieces) or 1.0
    t = tc
    for S, w in pieces:
        d = t_coast * ink2.plen(S) / tot
        sk.items.append(('s', S, w, 0.95, L + 0.2, t, max(0.03, d)))
        t += d * 0.92
    tr = T0 + dur * 0.36
    rivers = [(NILE_NUBIA, 1.4, 0.10), (NILE_MAIN, 2.3, 0.0), (NILE_ROSETTA, 1.8, 0.75), (NILE_DAMIETTA, 1.8, 0.75)]
    t_riv = dur * 0.16
    for R, w, f in rivers:
        P = smooth(*pr.P(R)) if len(R) > 2 else pr.P(R)
        if R is NILE_NUBIA:
            P = P[::-1]
        if R is NILE_MAIN:
            P = P   # drawn from Aswan downstream to the fork
        for S in _clip(P, panel):
            sk.items.append(('s', sk.wobble(S, 0.3), w, 0.95, L + 0.2, tr + t_riv * f, t_riv * (0.75 if f == 0 else 0.25)))
    # washes: land sand (the Red Sea occluded out of it), the valley strip and the Delta fields olive-grey
    tw_ = T0 + dur * 0.45
    land = np.vstack([med[:len(MED_COAST)], pr.P([(27.5, 45.0), (45.0, 45.0), (45.0, 10.0), (15.0, 10.0),
                                                        (15.0, 32.8)])])
    for P in [land] + isl:
        Q = C._clip_poly_rect(P, panel)
        if Q is not None:
            sk.items.append(('w', Q, tuple(SAND), 0.42, L, tw_, dur * 0.2))
    Q = C._clip_poly_rect(red, panel)
    if Q is not None:
        sk.items.append(('f', Q, 1.0, L + 0.1, tw_, 0.05))
    hw = 9 if view == 'egypt' else 6
    for poly_ in (_strip(pr.P(NILE_MAIN), hw), pr.P(DELTA_FIELDS)):
        Q = C._clip_poly_rect(poly_, panel)
        if Q is not None:
            sk.items.append(('w', Q, tuple(OLIVE), 0.42, L + 0.15, tw_ + dur * 0.04, dur * 0.2))
    # sea strokes
    ts = T0 + dur * 0.5
    lines = _water_lines([med, red], isl, panel, rng)
    td = dur * 0.24
    for Q in lines:
        f = (Q[0][1] - py0) / max(1, py1 - py0)
        sk.items.append(('s', sk.wobble(Q, 0.25), 0.9, 0.34, L + 0.2, ts + td * f, 0.12))
    pts = {k: pr(*v) for k, v in PLACES.items()}
    # labels
    tl_ = T0 + dur * 0.74
    sk.at(tl_)
    sk.on(L + 1)
    C._MAPCTX['safe'], C._MAPCTX['avoid'], C._MAPCTX['boxes'] = (1.0, 960, 540), (), []
    if labels:
        keys = None if labels is True else set(labels)
        for key, txt, where, dx, dy, anc, caps, sz, dot in _LABELS[view]:
            if keys is not None and key not in keys:
                continue
            x, y = pts[where] if isinstance(where, str) else pr(*where)
            if dot:
                C._dot(sk, x, y, r=5)
            C._mlabel(sk, txt, x + dx, y + dy, size=sz, caps=caps, anchor=anc, a=0.95,
                      track=(2 if not caps else None))
    # cartouche, top left inside the panel, with the blue rule
    sk.at(T0 + dur * 0.88)
    title = V['title']
    cw_ = tw(title.upper(), C.LBL_MIN, 'serif', C.LBL_MIN * 0.16)
    bx0, by0 = px0 + 8, py0 + 8
    sk.occ(_rect(bx0, by0, px0 + 60 + cw_, py0 + 92), dur=0.2)
    sk.add(poly((px0 + 8, py0 + 92), (px0 + 60 + cw_, py0 + 92), (px0 + 60 + cw_, py0 + 8)), w=1.3, a=0.85,
           wob=0.1, dur=0.2)
    label(sk, title, bx0 + 22, by0 + 36, size=C.LBL_MIN, anchor='lm')
    blue_rule(sk, bx0 + 58, by0 + 68, w=70, dur=0.25, lw=2.6)
    C._MAPCTX['safe'], C._MAPCTX['avoid'], C._MAPCTX['boxes'] = None, (), None
    sk.on(L)
    _fit(sk, i0, T0, dur, stretch=False)
    dr, mk = None, []
    if drift:
        sk.on(L + 0.6)
        a0 = drift_t0 if drift_t0 is not None else T0 + dur * 0.8
        dr = drift_line(sk, a0, drift_dur if drift_dur is not None else max(0.6, dur * 0.2), pr)
        sk.on(L)
    if marks:
        m0 = marks_t0 if marks_t0 is not None else T0 + dur * 0.8
        mk = fourteen_marks(sk, m0, marks_dur if marks_dur is not None else max(0.8, dur * 0.2), view, pr, n=marks)
    if not (drift_t0 or marks_t0):
        _fit(sk, i0, T0, dur, stretch=False)
    return dict(proj=pr, panel=panel, pts=pts, drift=dr, marks=mk, times=dict(coast=tc, rivers=tr, sea=ts, labels=tl_))


# =================================================================== timelines
TL_Y = 560
TL_X0, TL_X1 = 160, 3900
TL_K = 1.2      # px per year


def TL_X(year):
    """world x of a year (BCE negative) on the history timeline"""
    return 300 + (year + 2400) * TL_K


TL_MARKS = [   # key, year, name, date
    ('pt', -2350, 'Pyramid Texts', 'c. 2350 BCE'),
    ('abydos', -1850, 'Abydos festival', 'c. 1850 BCE'),
    ('hymn', -1450, 'Hymn to Osiris', 'c. 1450 BCE'),
    ('ani', -1250, 'Book of the Dead of Ani', 'c. 1250 BCE'),
    ('cb', -1147, 'Chester Beatty papyrus', 'c. 1147 BCE'),
    ('shabaka', -710, 'Shabaka Stone', 'c. 710 BCE'),
    ('hdt', -430, 'Herodotus', 'c. 430 BCE'),
    ('plu', 100, 'Plutarch', 'c. 100 CE'),
    ('philae', 537, 'Philae closes', 'c. 537 CE'),
]


def _tl_layout(y=TL_Y, ns=48, ds=40):
    """label boxes: alternate above / below; a label steps to a farther tier when it would touch a neighbour"""
    placed = {'up': [], 'down': []}
    out = {}
    for k, (key, yr, name, date) in enumerate(TL_MARKS):
        x = TL_X(yr)
        side = 'up' if k % 2 == 0 else 'down'
        wd = max(tw(name, ns), tw(date, ds, 'serif_i')) + 30
        for tier in range(4):
            off = 120 + tier * 130
            cy = y - off if side == 'up' else y + off
            b = (x - wd / 2, cy - 50, x + wd / 2, cy + 50)
            if not any(b[0] < q[2] and q[0] < b[2] and b[1] < q[3] and q[1] < b[3] for q in placed[side]):
                break
        placed[side].append(b)
        out[key] = (x, cy, side, b)
    return out


def tl_mark(sk, key, t0=None, dur=0.6, y=TL_Y, lay=None):
    """one dated mark: a tick and dot on the line, a leader, the name and date"""
    T0 = _t(sk, t0)
    lay = lay or _tl_layout(y)
    x, cy, side, b = lay[key]
    _, yr, name, date = [m for m in TL_MARKS if m[0] == key][0]
    sk.add(seg((x, y - 16), (x, y + 16)), w=2.6, dur=0.08)
    C._dot(sk, x, y, r=5, ring=False)
    s = -1 if side == 'up' else 1
    y_name = cy - 18 if side == 'up' else cy - 18
    y_lead_end = (b[3] + 4) if side == 'up' else (b[1] - 4)
    sk.add(seg((x, y + s * 22), (x, y_lead_end)), w=1.2, a=0.7, dur=0.12)
    _text(sk, name, x, y_name, size=48, dur=0.25)
    _text(sk, date, x, y_name + 52, size=40, font='serif_i', a=0.9)
    sk.t = T0 + dur
    return dict(x=x, box=b)


STORY = [('reign', 'reign'), ('chest', 'chest'), ('kite', 'search'), ('child', 'child'),
         ('balance', 'trial'), ('feather', 'judge')]


def story_emblem(sk, kind, x, y, s=1.0, w=2.4):
    """small ink emblems standing on (x, y): crook and flail, chest, kite, child, balance, feather"""
    def P(*pts):
        return np.array([(x + px * s, y + py * s) for px, py in pts], float)
    if kind == 'reign':
        sk.add(P(*[(-22 + 6 * math.sin(i / 9 * 0.0), 0 - i * 10) for i in range(10)]), w=w)
        sk.add(smooth(*P((-22, -90), (-22, -104), (-12, -114), (0, -108), (2, -96))), w=w)
        sk.add(seg(P((22, 0))[0], P((22, -94))[0]), w=w)
        for dx in (-10, 0, 10):
            sk.add(smooth(*P((22, -94), (36, -96), (44 + dx * 0.5, -84), (46 + dx, -58))), w=w * 0.75)
    elif kind == 'chest':
        sk.add(_close(P((-60, -6), (60, -6), (54, -48), (-54, -48))), w=w)
        sk.add(smooth(*P((-58, -48), (-30, -64), (30, -64), (58, -48))), w=w)
        sk.add(seg(P((-48, -20))[0], P((48, -20))[0]), w=w * 0.5, a=0.7)
    elif kind == 'kite':
        sk.add(smooth(*P((-70, -60), (-40, -80), (-12, -64), (0, -56))), w=w)
        sk.add(smooth(*P((70, -60), (40, -80), (12, -64), (0, -56))), w=w)
        sk.add(smooth(*P((-10, -60), (0, -48), (10, -60))), w=w)
        sk.add(poly(*P((-6, -50), (0, -24), (6, -50))), w=w * 0.8)
        sk.add(poly(*P((-4, -62), (0, -70), (4, -62))), w=w * 0.8)
    elif kind == 'child':
        sk.add(ell(x, y - 74 * s, 14 * s, 14 * s), w=w)
        sk.add(smooth(*P((10, -84), (20, -76), (18, -62), (22, -52))), w=w * 0.8)   # the side-lock
        sk.add(smooth(*P((-6, -60), (-18, -30), (-14, 0))), w=w)
        sk.add(smooth(*P((6, -60), (18, -30), (14, 0))), w=w)
        sk.add(smooth(*P((-2, -60), (-12, -66), (-14, -74))), w=w * 0.8)   # finger to the lips
    elif kind == 'balance':
        sk.add(seg(P((0, 0))[0], P((0, -96))[0]), w=w)
        sk.add(seg(P((-26, 0))[0], P((26, 0))[0]), w=w)
        sk.add(seg(P((-56, -90))[0], P((56, -90))[0]), w=w)
        for sx in (-56, 56):
            sk.add(poly(*P((sx - 18, -46), (sx, -90), (sx + 18, -46))), w=w * 0.6, a=0.8)
            sk.add(arc(x + sx * s, y - 46 * s, 20 * s, 9 * s, 0, 180), w=w)
    elif kind == 'feather':
        sk.add(smooth(*P((0, 0), (2, -40), (6, -80), (18, -104))), w=w)
        sk.add(smooth(*P((-2, -6), (-16, -40), (-14, -80), (2, -100), (18, -104))), w=w)
        for k in range(5):
            yy = -20 - k * 16
            sk.add(seg(P((-12 + k * 0.5, yy))[0], P((3, yy - 6))[0]), w=w * 0.45, a=0.6)


def timeline(sk, form='history', t0=0.0, dur=6.0, keys=None, y=TL_Y):
    """history: the long line with dated marks (the camera travels); story: six emblem marks in one frame"""
    T0 = _t(sk, t0)
    i0 = len(sk.items)
    if form == 'story':
        xs = np.linspace(280, 1640, 6)
        sk.at(T0)
        sk.add(seg((160, y), (1760, y)), w=3.0, dur=dur * 0.2)
        out = {}
        for k, ((kind, name), x) in enumerate(zip(STORY, xs)):
            sk.at(T0 + dur * (0.15 + 0.75 * k / 6))
            sk.add(seg((x, y - 14), (x, y + 14)), w=2.6, dur=0.08)
            story_emblem(sk, kind, x, y - 34, s=1.5)
            label(sk, name, x, y + 70, size=46)
            out[kind] = x
        _fit(sk, i0, T0, dur, stretch=False)
        return dict(x=out, y=y, world_w=1920)
    lay = _tl_layout(y)
    sk.at(T0)
    tl_dur = dur * 0.85
    x0, x1 = TL_X0, TL_X1
    sk.items.append(('s', sk.wobble(seg((x0, y), (x1, y)), 0.3), 3.0, 1.0, sk.layer, T0, tl_dur))
    # the turn of the era: BCE | CE
    xe = TL_X(0)
    te = T0 + tl_dur * (xe - x0) / (x1 - x0)
    sk.items.append(('s', seg((xe, y - 26), (xe, y + 26)), 1.6, 0.8, sk.layer, te, 0.1))
    sk.at(te)
    _text(sk, 'BCE', xe - 16, y + 52, size=36, font='serif_i', anchor='rm', a=0.8)
    _text(sk, 'CE', xe + 16, y + 52, size=36, font='serif_i', anchor='lm', a=0.8)
    out, boxes = {}, {}
    for key, yr, name, date in TL_MARKS:
        if keys is not None and key not in keys:
            continue
        x = TL_X(yr)
        tm = T0 + tl_dur * (x - x0) / (x1 - x0)
        r = tl_mark(sk, key, tm, dur=0.5, y=y, lay=lay)
        out[key], boxes[key] = x, r['box']
    _fit(sk, i0, T0, dur, stretch=False)
    return dict(x=out, y=y, labels=boxes, world_w=TL_X1 + 160)

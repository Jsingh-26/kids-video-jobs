"""Vertical teaser (9:16, 1080x1920, under 60 s) for The Loyal Mongoose, cut from the film itself: the same frames,
drawn without the film's wide text cards, reframed to a tall crop (a 780 px slice shown x1.38 under the hook, its centre set per
film shot in CROPS, with pans keyed to who the narration is about; never a full-width wide with tiny figures), with the story's key lines and its moral, ending on
"Full film on YouTube: Glow Films". No new animation.
usage: python3 teaser_tp.py mix.wav bed.wav short.mp4 [reel.mp4]   (env FFMPEG)
Two endings from the same pieces: the YouTube Short ends "Subscribe for more", the Instagram Reel "Follow for more"
(Jaspreet, Dec 2 2026: you subscribe on YouTube, you follow on Instagram)."""
import os, re, sys, math, subprocess, time
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MIX, BED, OUT, OUT_REEL = (sys.argv[1:5] + [None] * 4)[:4]
FF = os.environ.get('FFMPEG', 'ffmpeg')
FPS = 24
TW, TH = 1080, 1920
# The film frame is shown a little smaller than full height, so everything sits inside the phone's safe area
# (Gemini round 1: text in the top 12% and feet in the bottom 22% get covered by the app's buttons and captions).
# The bands above and below are plain paper, and the picture's edges melt into them like a wash.
SC = 1.38                    # tall pixels per film pixel (a 780 px slice; never a full-width wide: tiny figures on a phone)
PT = 480                     # picture top in the tall frame, under the hook (y 340/420)
CW = int(round(TW / SC))     # crop width in the 1920x1080 film frame (783)
PH = int(round(1080 * SC))   # picture height in the tall frame (1490)
TOP = (TH - PH) // 2 - 60    # 155: lifted so feet and floors keep well clear of the bottom 22% (Gemini, Too Shall Pass round 1)
EDGE = 90                    # soft edge, tall pixels
XFD = 0.3                    # dissolve between the teaser's pieces (Gemini round 1: the hard cut at 0:07 jarred)
SR = 48000


def plan():
    import film_mo as F
    V = lambda k: F.v(F.T(k))
    # (film start, film end, crop centre x at start, at end, overlays [(text, size, bold, y, t_from, t_to)] in segment time)
    # every piece also runs XFD past its end for the dissolve, so each end stays XFD clear of the next spoken word.
    # The Short's own hook line sits at the top of the picture through the whole Short (Glow Films plan, Dec 4).
    which = os.environ.get('TEASER_PLAN', '1')

    def hook(lines, segs):
        out = []
        for n, sg in enumerate(segs):
            a, e, c0, c1, ov = sg[:5]
            c0 = [c for c in CROP if c[1] > a - 0.5 and c[0] < e + 1.0]      # the shots this piece shows
            cw = sg[5] if len(sg) > 5 else CW
            dy = sg[6] if len(sg) > 6 else FY
            pm = sg[7] if len(sg) > 7 else None     # (picture from, picture to): film picture time for this piece
            if pm:
                c0 = [c for c in CROP if c[1] > pm[0] - 0.5 and c[0] < pm[1] + 1.0]
            # the hook fades in once; on later pieces it is already there, so a dissolve never dims it
            # (Gemini, Empty Boat round 1: the hook text vanished for a moment at a join)
            hk = [(txt, 58, True, 340 + 80 * i, 0.0 if n == 0 else -1.0, 99) for i, txt in enumerate(lines)]
            out.append([a, e, c0, c1, hk + ov, cw, dy, pm])
        # where the framing changes between pieces the picture cuts at the dissolve's middle (the sound still
        # dissolves), so the same figure never shows at two sizes at once (Empty Boat Short 1, round 1: read as a
        # glitch frame); a dip through paper was tried and read as unfinished line art (Only a Guest round 4)
        for n, o in enumerate(out):     # every piece is a different moment at x1.38: cut, never a double image
            o.append((n > 0, n < len(out) - 1))
        return [tuple(o) for o in out]

    CARD_Y = 560        # a clear 70 px under the two-line hook (round 1: the card at 470 sat on the hook's second line)
    import json as _j
    _W = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'narration.words.json')))

    def from_word(key, back):
        """film time of the word `back` words before the key word (so a piece starts on "The king's army", not "army")"""
        i = min(range(len(_W)), key=lambda k: abs(_W[k][1] - F.T(key)))
        return F.v(_W[i - back][1])

    ENDS = []        # (film time of a sentence end used by a piece, film time the next spoken word starts)

    def is_end(i):
        """a sentence ends at word i, but not at a quoted question followed by "he said" ("'Is that so?' he said.")"""
        if not re.search(r'[.?!]["\u201d\u2019\']?$', _W[i][0]):
            return False
        return i == len(_W) - 1 or not re.match(r'[a-z]', _W[i + 1][0])

    def sent_e(key, n=1):
        """film time of the end of the n-th sentence starting at the key word (so a piece never stops mid-line)"""
        i = min(range(len(_W)), key=lambda k: abs(_W[k][1] - F.T(key)))
        while True:
            if is_end(i):
                n -= 1
                if n == 0 or i == len(_W) - 1:
                    nxt = F.v(_W[i + 1][1]) if i + 1 < len(_W) else 1e9
                    # a film hold placed inside Whisper's span of the last word (its end runs late) ends the voice there
                    e_n = _W[i][2]
                    for g, _l in F.GAPS:
                        if _W[i][1] < g < e_n:
                            e_n = g
                    ENDS.append((F.v(e_n), nxt))
                    return F.v(e_n)
            i += 1

    def clamp(segs):
        """a hold after a sentence never runs into the next spoken word: each piece (and its XFD dissolve tail) stops
        0.1 s before the next word after the sentence it ends on (Gemini round 1: "He was..." cut off at the end card)"""
        out = []
        for sg in segs:
            a, e = sg[0], sg[1]
            ends = [x for x in ENDS if x[0] <= e + 1e-6 and x[0] > a]
            if ends:
                se, nxt = max(ends)
                e = max(se + 0.2, min(e, nxt - XFD - 0.1))
            out.append((a, e) + tuple(sg[2:]))
        return out

    FYC = 115               # pieces with a card: the picture sits a little lower, so the card has air above it
    FY = 150                # film row at the picture's top
    SCN = {sc.name: sc.start for sc in F.SCENES}
    SOBJ = {sc.name: sc for sc in F.SCENES}
    _order = [sc.name for sc in F.SCENES]
    END_OF = lambda n: SCN[_order[_order.index(n) + 1]] if _order.index(n) + 1 < len(_order) else F.DUR

    def SX(n, wx, t=None):
        """screen x in the film frame of world x in shot n at film time t (from the shot's own camera)"""
        sc = SOBJ[n]
        u = (t if t is not None else sc.start + 0.5) - sc.start
        z, cx, cy = sc.cam(u)
        return (wx - cx) * z + 960

    # Crop centre per film shot: a number, or keyframes [(film time, cx)] eased between (pans keyed to the narration)
    CROPS = {
        'hook': 1290, 'longago': [(t_, SX('longago', 985, t_)) for t_ in
                                 np.linspace(SCN['longago'] + 3.0, END_OF('longago'), 7)],
        'pup': 890, 'wild': 1050, 'trust': 950,
        'morning': [(SCN['morning'], SX('morning', 970, SCN['morning'] + 0.1)),
                    (V('morning_e'), SX('morning', 970, V('morning_e')))],
        'gone': [(V('cobra'), 1350), (V('toward_e') + 1.0, 1000)], 'rose': 1020, 'fought': 1050, 'slept': 1000,
        'proud': [(SCN['proud'], 700), (V('meet'), 1200)], 'path': 960, 'mouth': 930, 'callout': 1000,
        'threw': SX('threw', F.MOMP), 'broke': 960, 'still2': 1000,
        'inside': [(SCN['inside'], 500), (V('raninside') + 1.0, 930)],
        'backout': SX('backout', F.MGP - 50), 'wept': 960,
        'dusk': [(V('carried'), 1100), (V('carried') + 1.4, 700)]}
    CROP = [(SCN[n], END_OF(n), CROPS[n]) for n in _order if n in CROPS]
    ON = lambda k: F.v(F.T(k + '_on')) if (k + '_on') in F.TIMES else V(k)
    CARD = lambda txt, t0, size=76: [(txt, size, True, CARD_Y, t0, 99)]
    WIDE = 1420             # the wide gate frames keep the doorway, the gate and the figures in one line (plan); the
    # rest are ~780 px slices at x1.38 (CW): never a full-width wide with tiny figures

    def short1(v):
        """Wed Dec 30 7:30 PM (Instagram Reel): the guard. Trims in the plan's order: card 1's hold 2.0 -> 1.5 s; then the
        three 0.5 s holds go; then "One morning she had to fetch water from the well."; last, "The baby slept through
        all of it." Never drop "The mother never quite trusted it." or "It was small. The snake was not." If it runs
        under 48 s, "She raised the two side by side." goes in after the second sentence."""
        # beyond the plan (the real voice runs slower than the plan's 2.6 words/s): card 1's hold 1.0 s (v 5), then the
        # piece tails 0.3 -> 0.2 s and the short holds 0.25 -> 0.15 s (v 6)
        hold1 = 2.0 if v < 1 else (1.5 if v < 5 else 1.0)
        h = 0.5 if v < 2 else (0.25 if v < 6 else 0.15)
        pd = 0.3 if v < 6 else 0.2
        # the plan: "start where the mother is seated on the step": the yard is still drawing while the sentence is
        # said, so this piece shows the shot's last seconds, slowed, from the moment she sits (sound unchanged)
        segs = [(ON('longago') - 0.3, sent_e('longago', 1) + pd, 0, 0, [], CW, FY,
                 (SCN['longago'] + F.drawn_by(SOBJ['longago'], (8,)) + 1.2, END_OF('longago') - 0.05)),
                (ON('veryday') - 0.3, sent_e('veryday', 1) + pd, 0, 0, [], CW)]
        if v == -1:
            segs.append((ON('raised') - 0.3, sent_e('raised', 1) + 0.5, 0, 0, [], CW))
        segs.append((ON('wild') - 0.3, sent_e('wild', 2) + h, 0, 0, [], CW))
        if v < 3:
            segs.append((ON('morning') - 0.3, sent_e('morning', 1) + pd, 0, 0, [], CW))
        segs += [(ON('gone') - 0.3, sent_e('gone', 1) + pd, 0, 0, [], CW),
                 (ON('rose') - 0.3, sent_e('rose', 3) + h, 0, 0, [], CW),
                 (ON('fought') - 0.3, sent_e('fought', 1) + hold1, 0, 0,
                  CARD('It fought anyway.', V('fought') - (ON('fought') - 0.3) + 0.15), CW, FYC)]
        if v < 4:
            segs.append((ON('slept2') - 0.3, sent_e('slept2', 1) + h, 0, 0, [], CW))
        segs.append((ON('proud') - 0.3, sent_e('proud', 1) + h, 0, 0, [], CW))
        return segs

    def short2(v):
        """Thu Dec 31 6:30 PM (YouTube Short): the haste. Trims in the plan's order: the 1 s holds after "lay still",
        "understood" and the last card go to 0.5 s, then card 2's hold to 0.5 s; then "She went back out, and knelt in
        the spilled water."; then (beyond the plan) "She lifted the little one..."; then "She did not call out." Never drop "She did not go in and look.", "Then she
        understood." or "It changed nothing." The silence after "The mongoose lay still." never goes under 0.5 s.
        Beyond the plan (sized on the real voice), in order: "She lifted the little one who had guarded her son, and held
        it." (the wide of her kneeling, holding it, still shows it); "She ran inside." (the piece opens on "The baby was
        asleep in the cradle, unharmed."); "She threw the heavy pot." (the pot is then only heard, never seen thrown)."""
        h = 1.0 if v < 1 else 0.5
        hc = 1.0 if v < 2 else 0.5
        # (v 6 also takes 0.1 s off the tail after "seemed to be true.": on the real voice v 6 came to 57.51 s, and
        # dropping "She threw the heavy pot." (v 7) for 0.01 s would leave the pot only heard)
        # the hook keeps the gate, the mongoose and the mother (the doorway is left of frame): a 1450 wide made the
        # figures tiny in a thin band (contact sheet, Dec 6); the feared piece starts at film row 60 so the faint
        # imagined head in the sky is whole
        # the hook opened on a bare ground line (the yard draws itself in the film's first seconds, contact sheet Dec 7):
        # its picture starts once the mother and the mongoose are drawn and washed (shot 1 + 4.3 s), slowed to fit
        segs = [(ON('hook') - 0.3, sent_e('hook', 2) + 0.3, 0, 0, [], 1100, FY,
                 (SCN['hook'] + 4.3, sent_e('hook', 2) + 0.3)),
                (ON('feared') - 0.3, sent_e('feared', 1) + (0.4 if v < 6 else 0.3), 0, 0, [], 1500, 60)]
        if v < 5:
            segs.append((ON('callout') - 0.3, sent_e('callout', 2) + hc, 0, 0,
                         CARD('She did not look.', V('look') - (ON('callout') - 0.3) + 0.4), WIDE, FYC))
        else:
            segs.append((ON('look') - 0.3, sent_e('look', 1) + hc, 0, 0,
                         CARD('She did not look.', V('look') - (ON('look') - 0.3) + 0.4), WIDE, FYC))
        if v < 7:
            segs.append((ON('threw') - 0.3, min(sent_e('threw', 1) + 0.3, SCN['broke'] - XFD - 0.05), 0, 0, [], CW))
        segs += [(SCN['broke'] if v < 7 else ON('broke') - 0.3, sent_e('broke', 1) + 0.25, 0, 0, [], CW),
                 (ON('still2') - 0.3, sent_e('still2', 1) + h, 0, 0, [], WIDE)]
        if v < 6:
            segs.append((ON('raninside') - 0.3, sent_e('raninside', 4) + h, 0, 0, [], CW, 0))   # her head whole as the camera closes in
        else:       # beyond the plan, sized on the real voice: open on "The baby was asleep in the cradle, unharmed."
            segs.append((ON('cradle') - 0.3, sent_e('cradle', 3) + h, 0, 0, [], CW, 0))
        if v < 3:
            segs.append((ON('backout') - 0.3, sent_e('backout', 2) + 0.3, 0, 0, [], CW))
        elif v < 4:
            segs.append((ON('lifted') - 0.3, sent_e('lifted', 1) + 0.3, 0, 0, [], CW))
        segs += [(ON('wept') - 0.3, sent_e('wept', 2) + 0.4, 0, 0, [], WIDE),
                 (ON('onemoment') - 0.3, sent_e('onemoment', 2) + h, 0, 0,
                  CARD('One moment to look.', V('onemoment') - (ON('onemoment') - 0.3) + 0.3), CW, FYC)]
        return segs

    make, label, hk = {
        '1': (short1, 'Short 1', ['She never trusted the mongoose.', 'Then a cobra came.']),
        '2': (short2, 'Short 2', ['The truth was ten steps away.', 'She did not go and look.'])}[which]
    # Shorts stay under a minute (Glow Films rule); take the fewest trims that bring it to 58 s or less
    total_of = lambda sg: sum(nframes(a, e) / FPS for (a, e, *_r) in sg) - XFD * (len(sg) - 1) + END
    for v in range(9):
        segs = clamp(make(v))
        total = total_of(segs)
        if total <= 57.5:          # margin under 58 s for the encoder's last frames
            break
    if v == 0 and total < 48.0:
        segs = clamp(make(-1))
        total = total_of(segs)
    print(label, 'trims taken', v, 'length', round(total, 1), 's', flush=True)
    return hook(hk, segs)


END = 3.2                    # the end card


def font(size, bold):
    import film_mo as F
    return F.font(size, bold)


def text_layer(lines):
    """RGBA layer with Kalam lines, ink with a paper-coloured outline"""
    im = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for txt, size, bold, y in lines:
        f = font(size, bold)
        sw = max(4, size // 9)
        l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=sw)
        d.text((TW / 2 - (r - l) / 2 - l, y - (b - t) / 2 - t), txt, font=f, fill=(24, 23, 27, 255), stroke_width=sw,
               stroke_fill=(247, 244, 236, 255))
    return im


_BG = {}


def paper_tall():
    if 'p' not in _BG:
        import ink2
        P, G = ink2.paper()
        _BG['p'] = np.asarray(Image.fromarray(np.clip(P, 0, 255).astype(np.uint8)).rotate(90, expand=True).resize((TW, TH)),
                              np.float32)
        a = np.ones(PH, np.float32)
        r = np.arange(EDGE, dtype=np.float32) / EDGE
        a[:EDGE] = r * r * (3 - 2 * r)
        a[-EDGE:] = a[:EDGE][::-1]
        _BG['a'] = a[:, None, None]
    return _BG['p'], _BG['a']


def _edge(ph):
    if ph not in _BG:
        a = np.ones(ph, np.float32)
        r = np.arange(EDGE, dtype=np.float32) / EDGE
        a[:EDGE] = r * r * (3 - 2 * r)
        a[-EDGE:] = a[:EDGE][::-1]
        _BG[ph] = a[:, None, None]
    return _BG[ph]


def compose(fr, cx, cw=CW, fy0=0):
    """film frame (1080x1920x3 uint8) -> tall frame: a cw-wide slice around cx from film row fy0 down, scaled to the
    phone's width (780 px -> x1.38, so the figures read on a phone), on paper. The picture's top is always at y PT, under
    the two-line hook (y 340/420); the quote cards (y 560) sit in the picture's sky."""
    bg, _ = paper_tall()
    cw = int(min(1920, cw))
    sc = TW / cw
    fy0 = int(max(0, min(1080 - 200, fy0)))
    full = int(round((1080 - fy0) * sc))
    top = PT
    ph = min(full, TH - top)
    a = _edge(ph)
    x0 = int(round(min(1920 - cw, max(0, cx - cw / 2))))
    pic = np.asarray(Image.fromarray(fr[fy0:, x0:x0 + cw]).resize((TW, full), Image.LANCZOS)
                     .filter(ImageFilter.UnsharpMask(radius=1.4, percent=50, threshold=2)), np.float32)[:ph]
    out = bg.copy()
    out[top:top + ph] = bg[top:top + ph] * (1 - a) + pic * a
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def cx_at(crop, t):
    """crop centre at film time t from [(shot start, shot end, spec)]: spec is a number, or keyframes [(film time, cx)]
    eased between (pans keyed to who the narration is about)"""
    if not isinstance(crop, (list, tuple)):
        return crop
    spec = 960
    for (t0, t1, sp) in crop:
        if t0 - 1e-6 <= t < t1:
            spec = sp
            break
    else:
        if crop:
            spec = crop[0][2] if t < crop[0][0] else crop[-1][2]
    if not isinstance(spec, (list, tuple)):
        return spec
    if t <= spec[0][0]:
        return spec[0][1]
    for (a0, c0), (a1, c1) in zip(spec, spec[1:]):
        if t <= a1:
            u = (t - a0) / max(1e-6, a1 - a0)
            return c0 + (c1 - c0) * (0.5 - 0.5 * math.cos(math.pi * u))
    return spec[-1][1]


def reveal(u, t0, dur=0.8):
    return min(1.0, max(0.0, (u - t0) / dur))


def nframes(a, e):
    """frames in one piece: its length plus the dissolve into the next piece"""
    return int(round((e - a + XFD) * FPS))


def seg_frames(args):
    idx, (a, e, c0, c1, overlays, cw, dy, pm, (dip_in, dip_out)) = args
    import ink2, film_mo as F
    from stt import frame_at
    for sc in F.SCENES:            # the film's wide cards don't fit a tall frame; the teaser sets its own lines
        sc.texts = []
    path = f'teaser_seg_{idx:02d}.mp4'
    n = nframes(a, e)
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{TW}x{TH}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', path],
                         stdin=subprocess.PIPE)
    for k in range(n):
        t = a + k / FPS
        ink2.BOIL = int(t * FPS) // 2
        if pm:      # the picture runs from pm[0] to pm[1] over the piece (slowed), the sound stays the film's own
            t = pm[0] + (pm[1] - pm[0]) * k / max(1, n - 1)
        fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
        im = compose(fr, cx_at(c0, t), cw, dy)
        u = k / FPS
        lines = [(txt, size, bold, y) for (txt, size, bold, y, t0, t1) in overlays if t0 <= u <= t1]
        if lines:
            lay = text_layer(lines)
            al = np.asarray(lay, np.float32)
            # fade each line in as it arrives, out at its end
            mask = np.zeros((TH, TW), np.float32)
            for (txt, size, bold, y, t0, t1) in overlays:
                if t0 <= u <= t1:
                    # cards come in quickly (0.25 s): a slow fade read as a faint ghost text (Gemini, Short 1 round 3)
                    k_in = reveal(u, t0, 0.6 if y < 500 else 0.25) * (1 - reveal(u, t1 - 0.4, 0.4) if t1 < 90 else 1)
                    band = slice(max(0, int(y - size)), min(TH, int(y + size)))
                    mask[band] = np.maximum(mask[band], k_in)
            A = al[..., 3:4] / 255.0 * mask[..., None]
            base = np.asarray(im, np.float32)
            im = Image.fromarray((base * (1 - A) + al[..., :3] * A).astype(np.uint8))
        p.stdin.write(np.asarray(im, np.uint8).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode:
        raise RuntimeError('ffmpeg failed on teaser segment %d' % idx)
    print('teaser seg', idx, n, 'frames', flush=True)
    return path


END_LINES = {
    'short': [('Watch the full film', 68, False, 640), ('Glow Films', 132, True, 780), ('Wisdom Tales', 60, False, 930),
              ('Subscribe for more', 66, True, 1060)],
    'reel': [('Full film on YouTube', 68, False, 640), ('Glow Films', 132, True, 780), ('Wisdom Tales', 60, False, 930),
             ('Follow for more', 66, True, 1060)],
}


def end_card(kind='short'):
    import ink2
    P, G = ink2.paper()
    base = Image.fromarray(np.clip(P, 0, 255).astype(np.uint8)).resize((TH, TW)).rotate(90, expand=True).resize((TW, TH))
    n = int(round(END * FPS))
    path = f'teaser_end_{kind}.mp4'
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{TW}x{TH}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', path],
                         stdin=subprocess.PIPE)
    full = text_layer(END_LINES[kind])
    al = np.asarray(full, np.float32)
    b = np.asarray(base, np.float32)
    for k in range(n):
        u = k / FPS
        A = al[..., 3:4] / 255.0 * reveal(u, 0.2, 0.7)
        p.stdin.write((b * (1 - A) + al[..., :3] * A).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    return path


def audio(S):
    """the same pieces of the film's mix, laid end to end with equal-power dissolves (XFD), then the end card's music"""
    import soundfile as sf
    mix, _ = sf.read(MIX)
    bed, _ = sf.read(BED)
    pieces = []
    for (a, e, *_r) in S:
        n = nframes(a, e) * SR // FPS
        seg = mix[int(round(a * SR)):int(round(a * SR)) + n].copy()
        if len(seg) < n:
            seg = np.vstack([seg, np.zeros((n - len(seg), 2))])
        pieces.append(seg)
    # end card: the music carries on from where the last piece ended, and fades
    a = S[-1][1] + XFD
    n = int(round(END * FPS)) * SR // FPS
    seg = bed[int(round(a * SR)):int(round(a * SR)) + n].copy() * 1.6
    if len(seg) < n:
        seg = np.vstack([seg, np.zeros((n - len(seg), 2))])
    seg *= np.clip((END - np.arange(n) / SR) / 2.2, 0, 1)[:, None]
    pieces.append(seg)
    ov = int(round(XFD * FPS)) * SR // FPS
    th = np.linspace(0, np.pi / 2, ov)[:, None]
    total = sum(len(x) for x in pieces) - ov * (len(pieces) - 1)
    x = np.zeros((total, 2))
    pos = 0
    fd = int(0.04 * SR)
    for i, seg in enumerate(pieces):
        seg = seg.copy()
        if i == 0:
            seg[:fd] *= np.linspace(0, 1, fd)[:, None]
        else:
            seg[:ov] *= np.sin(th)
        if i < len(pieces) - 1:
            seg[-ov:] *= np.cos(th)
        x[pos:pos + len(seg)] += seg
        pos += len(seg) - ov
    sf.write('teaser.wav', x.astype(np.float32), SR, subtype='FLOAT')
    return len(x) / SR


if __name__ == '__main__':
    t0 = time.time()
    S = plan()
    if os.environ.get('TEASER_TEST'):          # quick check: a fraction of a second of each piece
        S = [(a, a + 0.25) + tuple(r) for (a, e, *r) in S]
    with Pool(os.cpu_count() or 2) as pool:
        parts = pool.map(seg_frames, list(enumerate(S)))
    dur = audio(S)
    durs = [nframes(a, e) / FPS for (a, e, *_r) in S] + [int(round(END * FPS)) / FPS]
    made = []
    for kind, out in (('short', OUT),):
        if not out:
            continue
        allp = parts + [end_card(kind)]
        # dissolve each piece into the next (every piece carries XFD extra at its end)
        cmd = [FF, '-y', '-loglevel', 'error']
        for pth in allp:
            cmd += ['-i', pth]
        chain, prev, off = [], '[0:v]', 0.0
        for i in range(1, len(allp)):
            off += durs[i - 1] - XFD
            lab = f'[v{i}]'
            cut = i < len(S) and S[i][8][0]
            tr = "transition=custom:expr='if(gt(P\\,0.5)\\,A\\,B)'" if cut else 'transition=fade'
            chain.append(f'{prev}[{i}:v]xfade={tr}:duration={XFD}:offset={off:.4f}{lab}')
            prev = lab
        cmd += ['-filter_complex', ';'.join(chain), '-map', prev, '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium',
                '-crf', '14', '-pix_fmt', 'yuv420p', 'teaser_pic.mp4']
        subprocess.run(cmd, check=True)
        subprocess.run([FF, '-y', '-loglevel', 'error', '-i', 'teaser_pic.mp4', '-i', 'teaser.wav', '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
        os.remove('teaser_pic.mp4'); os.remove(allp[-1])
        made.append(out)
    for pth in parts + ['teaser.wav']:
        os.remove(pth)
    print('teaser', made, round(dur, 1), 's in', round(time.time() - t0), 's', flush=True)

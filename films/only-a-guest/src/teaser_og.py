"""Vertical teaser (9:16, 1080x1920, under 60 s) for Only a Guest, cut from the film itself: the same frames,
drawn without the film's wide text cards, reframed to a tall crop (two-person wides shown whole, full width), with the story's key lines and its moral, ending on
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
SC = 1.38                    # tall pixels per film pixel
CW = int(round(TW / SC))     # crop width in the 1920x1080 film frame (783)
PH = int(round(1080 * SC))   # picture height in the tall frame (1490)
TOP = (TH - PH) // 2 - 60    # 155: lifted so feet and floors keep well clear of the bottom 22% (Gemini, Too Shall Pass round 1)
EDGE = 90                    # soft edge, tall pixels
XFD = 0.3                    # dissolve between the teaser's pieces (Gemini round 1: the hard cut at 0:07 jarred)
SR = 48000


def plan():
    import film_og as F
    V = lambda k: F.v(F.T(k))
    # (film start, film end, crop centre x at start, at end, overlays [(text, size, bold, y, t_from, t_to)] in segment time)
    # every piece also runs XFD past its end for the dissolve, so each end stays XFD clear of the next spoken word.
    # The Short's own hook line sits at the top of the picture through the whole Short (Glow Films plan, Dec 4).
    which = os.environ.get('TEASER_PLAN', '1')

    def hook(lines, segs):
        out = []
        for n, sg in enumerate(segs):
            a, e, c0, c1, ov = sg[:5]
            cw = sg[5] if len(sg) > 5 else CW
            dy = sg[6] if len(sg) > 6 else 0
            # the hook fades in once; on later pieces it is already there, so a dissolve never dims it
            # (Gemini, Empty Boat round 1: the hook text vanished for a moment at a join)
            hk = [(txt, 58, True, 340 + 80 * i, 0.0 if n == 0 else -1.0, 99) for i, txt in enumerate(lines)]
            out.append([a, e, c0, c1, hk + ov, cw, dy])
        # where the framing changes between pieces, dip through plain paper instead of cross-dissolving, so the same
        # figure never shows at two sizes at once (Empty Boat Short 1, round 1: read as a glitch frame)
        cws = [o[5] for o in out]
        for n, o in enumerate(out):
            o.append((n > 0 and cws[n - 1] != cws[n], n < len(out) - 1 and cws[n + 1] != cws[n]))
        return [tuple(o) for o in out]

    CARD_Y = 560        # a clear 70 px under the two-line hook (round 1: the card at 470 sat on the hook's second line)
    import json as _j
    _W = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'narration.words.json')))

    def from_word(key, back):
        """film time of the word `back` words before the key word (so a piece starts on "The king's army", not "army")"""
        i = min(range(len(_W)), key=lambda k: abs(_W[k][1] - F.T(key)))
        return F.v(_W[i - back][1])

    def sent_e(key, n=1):
        """film time of the end of the n-th sentence starting at the key word (so a piece never stops mid-line)"""
        i = min(range(len(_W)), key=lambda k: abs(_W[k][1] - F.T(key)))
        while True:
            if re.search(r'[.?!]["\u201d\u2019\']?$', _W[i][0]):
                n -= 1
                if n == 0 or i == len(_W) - 1:
                    return F.v(_W[i][2])
            i += 1

    W2 = 1920               # a two-person wide (hall, orchard), shown whole across the phone (plan section 7)
    NIGHT = 1000            # the cut-open palace: bed below, roof above; tall by nature
    NDY = 190               # ...shown lower in the frame, so the man on the roof stays clear of the hook and the card
    CARD = lambda txt, t0: [(txt, 76, True, CARD_Y, t0, 99)]

    def short1(v):
        """Fri Dec 18 7:30 PM, the night and the roof. Trims in the plan's order: card hold 2.0 -> 1.5 s, the hold after
        the dawn 1.0 -> 0.5 s; then, to stay under a minute: drop "'Who is there?' he called.", drop "I am looking
        for it.", drop the dawn piece."""
        segs = [(V('longago') - 0.3, sent_e('longago', 3) + 0.4, 1060, 1060, [], NIGHT, NDY),
                (V('night') - 0.25, sent_e('night', 2 if v >= 3 else 3) + 0.4, 1060, 1060, [], NIGHT, NDY),
                (V('friend') - 0.25, sent_e('friend', 2 if v >= 4 else 3) + 0.3, 1000, 1000, [], NIGHT, NDY),
                (V('acamel') - 0.25, sent_e('acamel', 4) + 0.4, 850, 850, [], 900, 260),
                (V('stranger') - 0.3, sent_e('stranger', 1) + (1.5 if v >= 1 else 2.0), 1000, 1000,
                 CARD('God, on a golden bed?', V('goldbed') - V('stranger') + 0.2), NIGHT, NDY)]
        if v < 5:
            segs.append((V('away') - 0.25, sent_e('away', 2) + (0.5 if v >= 2 else 1.0), 1060, 1060, [], NIGHT, NDY))
        segs.append((V('soon') - 0.3, sent_e('soon', 1) + 1.0, 1300, 1400, [], 1300))
        return segs

    def short2(v):
        """Sat Dec 19 6:30 PM, the hall. Trims in the plan's order: card hold 1.5 -> 1.0 s, the hold after "very still"
        1.0 -> 0.5 s; then: drop "The king sat very still.", then the opening piece. "Gone" is never cut."""
        segs = []
        if v < 4:
            segs.append((V('nextday') - 0.3, sent_e('nextday', 2) + 0.3, 960, 960, [], W2))
        segs += [(V('want') - 0.25, sent_e('want', 3) + 0.3, 1100, 1100, [], W2),
                 (V('notinn') - 0.25, sent_e('notinn', 2) + 0.3, 1200, 1200, [], 1400),
                 (V('before') - 0.25, sent_e('before', 6) + (1.0 if v >= 1 else 1.5), 1100, 1100,
                  CARD('And where are they now?', V('where') - V('before') + 0.2), W2),
                 (V('gone') - 0.25, sent_e('gone', 1) + 1.0, 1300, 1300, [], 1400),
                 (V('people') - 0.25, sent_e('people', 2) + 0.3, 960, 960, [], W2),
                 (V('turned') - 0.25, sent_e('turned', 1 if v >= 3 else 2) + (0.5 if v >= 2 else 1.0), 900, 900, [], W2),
                 (V('soon') - 0.3, sent_e('soon', 1) + 0.5, 1300, 1400, [], 1300)]
        return segs

    def short3(v):
        """Sun Dec 20 6:30 PM, the orchard. Trims in the plan's order: card hold 2.5 -> 2.0 s, the last hold 1.5 -> 1.0
        s; then: drop "He brought another. Sour again.", then "One day the owner came by.", then "The owner stared."
        The opening crown piece stays: it is where this Short says "Ibrahim" (plan: each Short names him once)."""
        segs = [(V('soon') - 0.3, sent_e('soon', 1) + 0.3, 1300, 1400, [], 1300)]
        if v >= 3:
            segs += [(V('years') - 0.3, sent_e('years', 1) + 0.3, 1100, 1100, [], W2),
                     (V('bring') - 0.25, sent_e('bring', 1) + 0.3, 1100, 1100, [], W2)]
        else:
            segs += [(V('years') - 0.3, sent_e('years', 3) + 0.3, 1100, 1100, [], W2)]
        segs += [
                 (V('brought') - 0.25, sent_e('brought', 2 if v >= 2 else 4) + 0.3, 1260, 1260, [], 1500),
                 (V('allyears') - 0.25, sent_e('allyears', 1) + 0.3, 1260, 1260, [], 1500),
                 (V('hired') - 0.25, sent_e('hired', 2) + (2.0 if v >= 1 else 2.5), 1300, 1300,
                  CARD('To guard. Not to taste.', V('taste') - V('hired') + 0.15), 1500),
                 (V('wasking') - 0.25 if v >= 4 else V('stared') - 0.25, sent_e('wasking' if v >= 4 else 'stared', 1 if v >= 4 else 2) + 0.4,
                  1300, 1460, [], 1300),
                 (V('easy') - 0.3, sent_e('easy', 2) + (1.0 if v >= 1 else 1.5), 1300, 1300, [], 1500)]
        return segs

    make, label, hk = {
        '1': (short1, 'Short 1', ['A stranger on the roof,', 'looking for his camel.']),
        '2': (short2, 'Short 2', ['A beggar asked the king', 'for a bed in his "inn".']),
        '3': (short3, 'Short 3', ['He guarded the orchard.', 'He never tasted a fruit.'])}[which]
    # Shorts stay under a minute (Glow Films rule); take the fewest trims that bring it to 58 s or less
    for v in range(6):
        segs = make(v)
        total = sum(nframes(a, e) / FPS for (a, e, *_r) in segs) - XFD * (len(segs) - 1) + END
        if total <= 58.0:
            break
    print(label, 'trims taken', v, 'length', round(total, 1), 's', flush=True)
    return hook(hk, segs)


END = 3.2                    # the end card


def font(size, bold):
    import film_og as F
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


def compose(fr, cx, cw=CW, dy=0):
    """film frame (1080x1920x3 uint8) -> tall frame: a cw-wide slice around cx, scaled to the phone's width, on paper,
    centred on the same middle line whatever its height (a full-width two-boat wide is 607 px tall)"""
    bg, _ = paper_tall()
    cw = int(min(1920, cw))
    ph = int(round(1080 * TW / cw))
    top = TOP + PH // 2 - ph // 2 + int(dy)
    ph = min(ph, TH - top)
    a = _edge(ph)
    x0 = int(round(min(1920 - cw, max(0, cx - cw / 2))))
    full = int(round(1080 * TW / cw))
    pic = np.asarray(Image.fromarray(fr[:, x0:x0 + cw]).resize((TW, full), Image.LANCZOS)
                     .filter(ImageFilter.UnsharpMask(radius=1.4, percent=50, threshold=2)), np.float32)[:ph]
    out = bg.copy()
    out[top:top + ph] = bg[top:top + ph] * (1 - a) + pic * a
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def reveal(u, t0, dur=0.8):
    return min(1.0, max(0.0, (u - t0) / dur))


def nframes(a, e):
    """frames in one piece: its length plus the dissolve into the next piece"""
    return int(round((e - a + XFD) * FPS))


def seg_frames(args):
    idx, (a, e, c0, c1, overlays, cw, dy, (dip_in, dip_out)) = args
    import ink2, film_og as F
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
        fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
        cx = c0 + (c1 - c0) * (0.5 - 0.5 * math.cos(math.pi * min(1, k / max(1, n - 1))))
        im = compose(fr, cx, cw, dy)
        u = k / FPS
        # a dip join: the outgoing picture is all paper by the dissolve's middle, the incoming one only starts there
        dk = 0.0
        if dip_out and u > n / FPS - XFD:
            dk = min(1.0, 2 * (u - (n / FPS - XFD)) / XFD)
        if dip_in and u < XFD:
            dk = max(dk, min(1.0, 2 * (1 - u / XFD)))
        if dk > 0:
            bg, _ = paper_tall()
            im = Image.fromarray((np.asarray(im, np.float32) * (1 - dk) + bg * dk).astype(np.uint8))
        lines = [(txt, size, bold, y) for (txt, size, bold, y, t0, t1) in overlays if t0 <= u <= t1]
        if lines:
            lay = text_layer(lines)
            al = np.asarray(lay, np.float32)
            # fade each line in as it arrives, out at its end
            mask = np.zeros((TH, TW), np.float32)
            for (txt, size, bold, y, t0, t1) in overlays:
                if t0 <= u <= t1:
                    k_in = reveal(u, t0, 0.6) * (1 - reveal(u, t1 - 0.4, 0.4) if t1 < 90 else 1)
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
            chain.append(f'{prev}[{i}:v]xfade=transition=fade:duration={XFD}:offset={off:.4f}{lab}')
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

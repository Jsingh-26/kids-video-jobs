"""Vertical teaser (9:16, 1080x1920, under 60 s) for Angulimala, cut from the film itself: the same frames,
drawn without the film's wide text cards, reframed to a tall crop, with the story's key lines and its moral, ending on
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
    import film_ag as F
    V = lambda k: F.v(F.T(k))
    # (film start, film end, crop centre x at start, at end, overlays [(text, size, bold, y, t_from, t_to)] in segment time)
    # every piece also runs XFD past its end for the dissolve, so each end stays XFD clear of the next spoken word.
    # The Short's own hook line sits at the top of the picture through the whole Short (Glow Films plan, Dec 4).
    which = os.environ.get('TEASER_PLAN', '1')

    def hook(lines, segs):
        out = []
        for (a, e, c0, c1, ov) in segs:
            hk = [(txt, 58, True, 340 + 80 * i, 0.0, 99) for i, txt in enumerate(lines)]
            out.append((a, e, c0, c1, hk + ov))
        return out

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
            if re.search(r'[.?!]["\u201d]?$', _W[i][0]):
                n -= 1
                if n == 0 or i == len(_W) - 1:
                    return F.v(_W[i][2])
            i += 1

    if which == '1':        # Mon Dec 14 7:30 PM: the chase (the turn)
        return hook(['He could outrun a horse.', 'Not this monk.'], [
            (V('hook') - 0.3, V('never_e') + 0.4, 970, 970, []),
            (V('ranas') - 0.25, sent_e('hurry') + 0.3, 950, 930, []),
            (V('still') - 0.25, V('still_e') + 0.6, 950, 950, []),
            (V('atlast') - 0.25, V('stop_e') + 0.8, 900, 760,
             [('Stop, monk!', 84, True, CARD_Y, V('stop') - V('atlast') + 0.25, 99)]),
            (V('kept') - 0.25, V('nowyou_e') + 0.8, 1000, 1000,
             [('I have stopped.', 74, True, CARD_Y, V('ihave') - V('kept') + 0.45, 99),
              ('Now you stop.', 74, True, CARD_Y + 88, V('nowyou') - V('kept') + 0.25, 99)]),
            (V('istopped') - 0.25, V('running_e') + 0.6, 950, 950, []),   # the answer alone; the question is cut
            (V('fell') - 0.25, min(sent_e('fell') + 1.2, V('never2') - 0.4), 960, 960, []),   # ends on the sword in the grass; the moral is Short 2's
        ])
    return hook(['The whole village', 'knew his face.'], [      # Tue Dec 15 6:30 PM: the stones (the consequence)
        (V('followed') - 0.25, V('became_e') + 0.4, 1420, 1380, []),
        (V('village') - 0.25, V('stones_e') + 0.7, 820, 960, []),
        # "He came back hurt ... They will never forgive me" is cut: the stones go straight to "Bear it"
        (V('bear') - 0.25, V('nowstop_e') + 0.9, 970, 970,
         [('Now stop running away.', 70, True, CARD_Y, V('nowstop') - V('bear') + 0.25, 99)]),   # one line: stays above the monk's head
        (V('next') - 0.25, V('didnot_e') + 0.9, 700, 1140, []),
        (V('moment') - 0.3, sent_e('moment', 2) + 0.7, 960, 960, []),
    ])


END = 3.2                    # the end card


def font(size, bold):
    import film_ag as F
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


def compose(fr, cx):
    """film frame (1080x1920x3 uint8) -> tall frame: a CW-wide slice around cx, SC times larger, on paper"""
    bg, a = paper_tall()
    x0 = int(round(min(1920 - CW, max(0, cx - CW / 2))))
    pic = np.asarray(Image.fromarray(fr[:, x0:x0 + CW]).resize((TW, PH), Image.LANCZOS)
                     .filter(ImageFilter.UnsharpMask(radius=1.4, percent=50, threshold=2)), np.float32)
    out = bg.copy()
    out[TOP:TOP + PH] = bg[TOP:TOP + PH] * (1 - a) + pic * a
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def reveal(u, t0, dur=0.8):
    return min(1.0, max(0.0, (u - t0) / dur))


def nframes(a, e):
    """frames in one piece: its length plus the dissolve into the next piece"""
    return int(round((e - a + XFD) * FPS))


def seg_frames(args):
    idx, (a, e, c0, c1, overlays) = args
    import ink2, film_ag as F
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
        im = compose(fr, cx)
        u = k / FPS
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
        S = [(a, a + 0.25, c0, c1, ov) for (a, e, c0, c1, ov) in S]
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

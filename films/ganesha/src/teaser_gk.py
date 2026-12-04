"""Vertical teaser (9:16, 1080x1920, under 60 s) for You Are My World, cut from the film itself: the same frames,
drawn without the film's wide text cards, reframed to a tall crop, with the story's key lines and its moral, ending on
"Full film on YouTube: Glow Films". No new animation.
usage: python3 teaser_tp.py mix.wav bed.wav short.mp4 [reel.mp4]   (env FFMPEG)
Two endings from the same pieces: the YouTube Short ends "Subscribe for more", the Instagram Reel "Follow for more"
(Jaspreet, Dec 2 2026: you subscribe on YouTube, you follow on Instagram)."""
import os, sys, math, subprocess, time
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
TOP = (TH - PH) // 2         # 215
EDGE = 90                    # soft edge, tall pixels
XFD = 0.3                    # dissolve between the teaser's pieces (Gemini round 1: the hard cut at 0:07 jarred)
SR = 48000


def plan():
    import film_gk as F
    V = lambda k: F.v(F.T(k))
    # a piece starts 0.25 s before the first spoken word of its sentence, never on a key word mid-sentence
    # (film start, film end, crop centre x at start, at end, overlays [(text, size, bold, y, t_from, t_to)] in segment time)
    # every piece also runs XFD past its end for the dissolve, so each end stays XFD clear of the next spoken word
    if os.environ.get('TEASER_PLAN') == '2':
        # Short 2 (Tuesday): the brother who lost, and what his parents told him
        return [
            (F.v(50.36) - 0.25, V('kpea_e') + 0.35, 600, 420, [('One brother raced', 64, True, 540, 0.2, 99),
                                                              ('around the whole world.', 64, True, 625, 0.2, 99)]),
            (V('oceans') - 0.2, V('rest_e') + 0.4, 760, 760, []),
            # Gemini round 2: the brother and the fruit must be in frame when he sees them, so the crop pans to them and back
            (V('sunset') - 0.3, V('heard_e') + 0.6,
             [(0.0, 360), (V('saw') - 0.7 - (V('sunset') - 0.3), 360), (V('saw') + 0.4 - (V('sunset') - 0.3), 1400),
              (V('saw_e') - (V('sunset') - 0.3), 1400), (V('heard') + 0.5 - (V('sunset') - 0.3), 540)], None,
             [('His brother had already won.', 60, True, 540, V('heard') - (V('sunset') - 0.3), 99)]),
            (V('shout') - 0.25, V('real_e') + 1.2, 720, 720, [('Every mile of it was real.', 64, True, 540, V('real') - V('shout') + 0.25, 99)]),
            (V('crown') - 0.25, V('hill_e') + 1.0, 780, 960, []),
            (F.v(122.24) - 0.25, V('left_e') + 0.35, 960, 960, []),  # start on "So Shiva and Parvati" (Gemini round 4)
            (V('nobring') - 0.3, V('fruitis_e') + 2.0, 840, 860, [('You are the fruit.', 74, True, 540, V('fruitis') - V('nobring') + 0.3, 99)]),
        ]
    S = [
        (V('hook') - 0.3, V('ways_e') + 0.6, 960, 960, [('Wisdom Tales', 56, False, 340, 0.0, 3.2)]),
        (V('wanted') - 0.25, V('first_e') + 0.35, 760, 640, []),
        (F.v(50.36) - 0.25, V('kpea_e') + 0.35, 600, 420, []),
        (V('forests') - 0.2, V('forests_e') + 0.35, 760, 760, []),
        (F.v(62.74) - 0.25, V('glook_e') + 0.35, 1000, 1000, []),
        (V('stood') - 0.25, V('satdown_e') + 0.5, 1300, 900, []),
        (V('notleft') - 0.25, V('myworld_e') + 1.4, 700, 1290,
         [('You are my world.', 74, True, 540, V('myworld') - V('notleft') + 0.25, 99)]),
        (V('twoways') - 0.3, V('who_e') + 1.2, 960, 960,
         [('How far it goes.', 64, True, 540, V('howfar') - V('twoways') + 0.3, 99),
          ('And who is in it.', 64, True, 630, V('who') - V('twoways') + 0.3, 99)]),
    ]
    return S


END = 3.2                    # the end card


def font(size, bold):
    import film_gk as F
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
    import ink2, film_gk as F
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
        if isinstance(c0, list):     # keyed crop: [(segment time, centre x)], eased between keys
            u_ = k / FPS
            cx = c0[-1][1]
            for (ua, xa), (ub, xb) in zip(c0, c0[1:]):
                if u_ <= ub:
                    q = 0.0 if u_ <= ua else (u_ - ua) / max(1e-6, ub - ua)
                    cx = xa + (xb - xa) * (0.5 - 0.5 * math.cos(math.pi * q))
                    break
        else:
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
    'short': [('Watch the full film', 68, False, 740), ('Glow Films', 132, True, 880), ('Wisdom Tales', 60, False, 1030),
              ('Subscribe for more', 66, True, 1160)],
    'reel': [('Full film on YouTube', 68, False, 740), ('Glow Films', 132, True, 880), ('Wisdom Tales', 60, False, 1030),
             ('Follow for more', 66, True, 1160)],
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

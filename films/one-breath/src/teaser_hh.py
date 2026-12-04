"""Vertical teasers (9:16, 1080x1920, under 60 s) for One Breath Apart, cut from the film itself: the same frames,
drawn without the film's wide text cards, reframed to a tall crop, with the story's key lines and its moral, ending on
"Full film on YouTube: Glow Films". No new animation.
usage: python3 teaser_hh.py mix.wav bed.wav short1.mp4 [short2.mp4]   (env FFMPEG)
Two Shorts, each a tiny complete story with its moral: Short 1 follows the sword (the question, the insult, hell, the
sheathing, heaven); Short 2 follows the man (his fear, his question, the sword, both gates, his feet). One file per Short
goes to YouTube and Instagram alike, ending on "Subscribe for more" (Jaspreet, Dec 2 2026)."""
import os, sys, math, subprocess, time
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MIX, BED, OUT, OUT2 = (sys.argv[1:5] + [None] * 4)[:4]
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


def plan(kind=1):
    import film_hh as F
    V = lambda k: F.v(F.T(k))
    G = 990                    # crop centre for the garden two-shot (both men in the slice)
    HELL = ('This is the gate of hell.', 66, True, 400)
    HEAV = ('And this is the gate of heaven.', 60, True, 400)
    # (film start, film end, crop centre x at start, at end, overlays [(text, size, bold, y, t_from, t_to)] in segment time)
    # every piece also runs XFD past its end for the dissolve, so each end stays XFD clear of the next spoken word
    if kind == 1:
        S = [
            (V('hook') - 0.3, V('breath_e') + 0.8, 900, 960, [('Wisdom Tales', 56, False, 400, 0.0, 3.4)]),
            (V('master') - 0.25, V('hell1_e') + 0.35, G, G, []),
            (V('you') - 0.25, V('beggar_e') + 0.35, G, G, []),
            (V('flew') - 0.3, V('rose_e') + 0.4, 900, 960, []),
            (V('lookedup') - 0.25, V('gatehell_e') + 1.2, 1150, 1150, [HELL[:4] + (V('gatehell') - V('lookedup') + 0.25, 99)]),
            (V('stopped') - 0.25, V('stopped_e') + 1.0, G, G, []),
            (V('lowered') - 0.25, V('bowdeep_e') + 0.8, G, G, []),
            (V('smiled') - 0.25, V('gateheaven_e') + 1.0, 1150, 1150, [HEAV[:4] + (V('gateheaven') - V('smiled') + 0.25, 99)]),
            (V('apart') - 0.3, V('apart_e') + 1.2, 980, 980, [('One breath apart.', 80, True, 400, 0.7, 99)]),
        ]
    else:
        S = [
            # opens on the night scene itself, after its dissolve from the path (Gemini, Short 2 round 1)
            (V('night') - 0.25, V('waiting_e') + 0.8, 800, 840,
             [('Wisdom Tales', 56, False, 400, 0.0, 3.4)]),
            (V('bowed') - 0.25, V('hell1_e') + 0.35, G, G, []),
            # the master's insult, so a first-time viewer knows why the sword comes out (Gemini, Short 2 round 1)
            (V('you') - 0.25, V('beggar_e') + 0.35, G, G, []),
            (V('flew') - 0.3, V('rose_e') + 0.4, 900, 960, []),
            (V('gatehell') - 0.25, V('gatehell_e') + 1.2, 1150, 1150, [HELL[:4] + (0.25, 99)]),
            (V('understood') - 0.25, V('risked_e') + 0.4, G, G, []),
            (V('slid') - 0.25, V('bowdeep_e') + 0.8, G, G, []),
            (V('gateheaven') - 0.25, V('gateheaven_e') + 1.0, 1150, 1150, [HEAV[:4] + (0.25, 99)]),
            (V('found') - 0.25, V('feet_e') + 1.0, 960, 820, []),
            (V('apart') - 0.3, V('apart_e') + 1.2, 980, 980, [('One breath apart.', 80, True, 400, 0.7, 99)]),
        ]
    return S


END = 3.2                    # the end card


def font(size, bold):
    import film_hh as F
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
    idx, (a, e, c0, c1, overlays), tag = args
    import ink2, film_hh as F
    from stt import frame_at
    for sc in F.SCENES:            # the film's wide cards don't fit a tall frame; the teaser sets its own lines
        sc.texts = []
    path = f'teaser{tag}_seg_{idx:02d}.mp4'
    n = nframes(a, e)
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{TW}x{TH}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', path],
                         stdin=subprocess.PIPE)
    for k in range(n):
        t = a + k / FPS
        ink2.BOIL = int(t * FPS) // 2
        td = t
        if tag == 2 and idx == 0:  # Short 2 opens on the night scene alone: hold it until its dissolve from the path is done
            td = max(t, F.SCENES[3].start + F.XF)
        fr = np.clip(frame_at(td), 0, 255).astype(np.uint8)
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
    'short': [('Full film on YouTube', 68, False, 640), ('Glow Films', 132, True, 780), ('Wisdom Tales', 60, False, 930),
              ('Subscribe for more', 66, True, 1060)],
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


def audio(S, WAV='teaser.wav'):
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
    sf.write(WAV, x.astype(np.float32), SR, subtype='FLOAT')
    return len(x) / SR


if __name__ == '__main__':
    t0 = time.time()
    for tag, out in ((1, OUT), (2, OUT2)):
        if not out:
            continue
        S = plan(tag)
        if os.environ.get('TEASER_TEST'):          # quick check: a fraction of a second of each piece
            S = [(a, a + 0.25, c0, c1, ov) for (a, e, c0, c1, ov) in S]
        with Pool(os.cpu_count() or 2) as pool:
            parts = pool.map(seg_frames, [(i, x, tag) for i, x in enumerate(S)])
        wav = f'teaser{tag}.wav'
        dur = audio(S, wav)
        durs = [nframes(a, e) / FPS for (a, e, *_r) in S] + [int(round(END * FPS)) / FPS]
        allp = parts + [end_card('short')]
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
        subprocess.run([FF, '-y', '-loglevel', 'error', '-i', 'teaser_pic.mp4', '-i', wav, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
        os.remove('teaser_pic.mp4'); os.remove(allp[-1])
        for pth in parts + [wav]:
            os.remove(pth)
        print('teaser', tag, out, round(dur, 1), 's in', round(time.time() - t0), 's', flush=True)

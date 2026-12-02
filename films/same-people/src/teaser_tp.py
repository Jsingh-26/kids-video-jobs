"""Vertical teaser (9:16, 1080x1920, under 60 s) for You Get How You See, cut from the film itself: the same frames,
drawn without the film's wide text cards, reframed to a tall crop, with the story's key lines and its moral, ending on
"Full film on YouTube: Glow Films". No new animation.
usage: python3 teaser_tp.py mix.wav bed.wav out.mp4   (env FFMPEG)"""
import os, sys, math, subprocess, time
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MIX, BED, OUT = (sys.argv[1:4] + [None] * 3)[:3]
FF = os.environ.get('FFMPEG', 'ffmpeg')
FPS = 24
TW, TH = 1080, 1920
CW = 608                     # crop width in the 1920x1080 film frame (full height)
SR = 48000


def plan():
    import film_tp as F
    V = lambda k: F.v(F.T(k))
    # (film start, film end, crop centre x at start, at end, overlays [(text, size, bold, y, t_from, t_to)] in segment time)
    S = [
        (V('hook') - 0.3, V('notsame_e') + 0.5, 560, 960, [('Wisdom Tales', 56, False, 262, 0.0, 3.2)]),
        (V('q1') - 0.2, V('q1_e') + 0.3, 1240, 1240, []),
        (V('q2') - 0.25, V('q2_e') + 0.35, 700, 700, []),
        (V('cheats') - 0.2, V('glad1_e') + 0.35, 1380, 1380, []),
        (V('sorry') - 0.25, V('same1_e') + 0.45, 640, 640, []),
        (V('good') - 0.25, V('hurt_e') + 0.35, 1290, 1290, []),
        (V('beglad') - 0.2, V('same2_e') + 0.5, 600, 600, []),
        (V('grandf') - 0.25, V('why_e') + 0.4, 960, 960, []),
        (V('gave') - 0.25, V('lookat_e') + 1.2, 1000, 1000,
         [('It is not the place.', 70, True, 300, V('notplace') - V('gave') + 0.25, 99),
          ('It is the way you look at it.', 70, True, 400, V('lookat') - V('gave') + 0.25, 99)]),
        (V('newtown') - 0.3, V('neweyes_e') + 1.0, 560, 560,
         [('A road can take you to a new town.', 58, True, 300, 0.3, 99),
          ('It cannot give you new eyes.', 58, True, 385, V('neweyes') - V('newtown') + 0.3, 99)]),
    ]
    return S


END = 3.2                    # the end card


def font(size, bold):
    import film_tp as F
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


def reveal(u, t0, dur=0.8):
    return min(1.0, max(0.0, (u - t0) / dur))


def seg_frames(args):
    idx, (a, e, c0, c1, overlays) = args
    import ink2, film_tp as F
    from stt import frame_at
    for sc in F.SCENES:            # the film's wide cards don't fit a tall frame; the teaser sets its own lines
        sc.texts = []
    path = f'teaser_seg_{idx:02d}.mp4'
    n = int(round((e - a) * FPS))
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{TW}x{TH}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', path],
                         stdin=subprocess.PIPE)
    for k in range(n):
        t = a + k / FPS
        ink2.BOIL = int(t * FPS) // 2
        fr = np.clip(frame_at(t), 0, 255).astype(np.uint8)
        cx = c0 + (c1 - c0) * (0.5 - 0.5 * math.cos(math.pi * min(1, k / max(1, n - 1))))
        x0 = int(round(min(1920 - CW, max(0, cx - CW / 2))))
        im = Image.fromarray(fr[:, x0:x0 + CW]).resize((TW, TH), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))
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


def end_card():
    import ink2
    P, G = ink2.paper()
    base = Image.fromarray(np.clip(P, 0, 255).astype(np.uint8)).resize((TH, TW)).rotate(90, expand=True).resize((TW, TH))
    n = int(round(END * FPS))
    path = 'teaser_end.mp4'
    p = subprocess.Popen([FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{TW}x{TH}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', path],
                         stdin=subprocess.PIPE)
    full = text_layer([('Full film on YouTube', 72, False, 760), ('Glow Films', 132, True, 900), ('Wisdom Tales', 60, False, 1060)])
    al = np.asarray(full, np.float32)
    b = np.asarray(base, np.float32)
    for k in range(n):
        u = k / FPS
        A = al[..., 3:4] / 255.0 * reveal(u, 0.2, 0.7)
        p.stdin.write((b * (1 - A) + al[..., :3] * A).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    return path


def audio(S):
    import soundfile as sf
    mix, _ = sf.read(MIX)
    bed, _ = sf.read(BED)
    out = []
    fd = int(0.06 * SR)
    for (a, e, *_r) in S:
        n = int(round((e - a) * FPS)) * SR // FPS
        seg = mix[int(round(a * SR)):int(round(a * SR)) + n].copy()
        if len(seg) < n:
            seg = np.vstack([seg, np.zeros((n - len(seg), 2))])
        seg[:fd] *= np.linspace(0, 1, fd)[:, None]
        seg[-fd:] *= np.linspace(1, 0, fd)[:, None]
        out.append(seg)
    # end card: the music carries on from where the last segment ended, and fades
    a = S[-1][1]
    n = int(round(END * FPS)) * SR // FPS
    seg = bed[int(round(a * SR)):int(round(a * SR)) + n].copy() * 1.6
    if len(seg) < n:
        seg = np.vstack([seg, np.zeros((n - len(seg), 2))])
    seg *= np.clip((END - np.arange(n) / SR) / 2.2, 0, 1)[:, None]
    seg[:fd] *= np.linspace(0, 1, fd)[:, None]
    out.append(seg)
    x = np.vstack(out)
    sf.write('teaser.wav', x.astype(np.float32), SR, subtype='FLOAT')
    return len(x) / SR


if __name__ == '__main__':
    t0 = time.time()
    S = plan()
    if os.environ.get('TEASER_TEST'):          # quick check: a fraction of a second of each piece
        S = [(a, a + 0.25, c0, c1, ov) for (a, e, c0, c1, ov) in S]
    with Pool(os.cpu_count() or 2) as pool:
        parts = pool.map(seg_frames, list(enumerate(S)))
    parts.append(end_card())
    with open('teaser_list.txt', 'w') as f:
        for pth in parts:
            f.write(f"file '{os.path.abspath(pth)}'\n")
    subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'teaser_list.txt', '-c', 'copy', 'teaser_pic.mp4'],
                   check=True)
    dur = audio(S)
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', 'teaser_pic.mp4', '-i', 'teaser.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], check=True)
    for pth in parts + ['teaser_pic.mp4', 'teaser.wav', 'teaser_list.txt']:
        os.remove(pth)
    print('teaser', OUT, round(dur, 1), 's in', round(time.time() - t0), 's', flush=True)

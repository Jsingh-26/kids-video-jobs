"""Pompeii Short, Astra fix round (Dec 23). Same voice, same film drawings, rebuilt from the film's own code:
  - new hook and title ("At 17, he watched Vesuvius erupt"); the old one claimed he was the only eyewitness, which is
    false: his letters are the only eyewitness account that survives
  - Pliny the Younger named where he first appears (new voice line), and the line "That choice is why we know what
    happened next" replaced by "His letters are the only eyewitness account of the eruption that survives"
    (both lines voiced by .github/workflows/short-fix-pompeii.yml into audio/pompeii-short/)
  - the opening starts on the finished terrace with the first puff and the column grows on without stepping back to a
    bare mountain; the crop keeps the uncle's head and shoulder in frame
  - the seated boy has shins and feet (cast.py pose 'seated_write_shins', ch0 shot 010)
  - captions sit left of the right-hand buttons (box centre x 510, text at most 760 px) and wrap sooner
  - end card: the full film's title larger than the series name
  python3 short_fix.py FINISH_OUT_DIR OUT_DIR   (FINISH_OUT_DIR: voice_stem.wav and music_stem.wav from finish.py)
Writes OUT_DIR/short1.mp4, cover.jpg, short1.txt (narration as read), captions.txt (times) and short1.json.
"""
import json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC_DIR, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], SRC_DIR]
import shorts as SH                       # layout helpers of the original Short
import myth, ink2

os.makedirs(OUT, exist_ok=True)
T, W, H, FPS, SR = SH.T, SH.W, SH.H, SH.FPS, SH.SR
PAPER, INK, RED = SH.PAPER, SH.INK, SH.RED
SH.CROP['001'] = (1150, 860)              # keep the uncle (film x 450-660) well inside the left edge
SH.CROP['005'] = (1150, 1140)             # uncle (720-910), boy (1410-1540) inside, no pan; clear of the film's title text (x < 545)
HOOK = ['AT 17, HE WATCHED', 'VESUVIUS ERUPT.']
TITLE = 'At 17, he watched Vesuvius erupt'
NEW = os.path.join(ROOT, 'audio', 'pompeii-short')
NEW_GAIN = 10 ** (-0.7 / 20)              # new lines -16.3 LUFS, the film's voice stem -17.0
NEW_SPANS = [(0.55, 7.8), (9.175, 14.375)]    # voiced spans of the two new lines in narration.wav
TAIL = 0.45
HOLD = 1.0          # the writing hand stays on screen after the last word
FADE = 0.9          # the picture eases out
CARD_IN = 1.0       # the card's lines finish coming in this long after the fade ends (last line fully in at ~1.9 s)
CARD_HOLD = 2.6     # then the whole card holds

# the Short's pieces: voice source, its span, and the film time the picture runs through (linear)
PIECES = [
    dict(v='film', a=1.2, b=13.22, pic=(9.0, 13.22)),          # p1 over the finished terrace, the first puff growing
    dict(v='film', a=13.22, b=22.75, pic=(13.22, 22.75)),      # p2, first sentence: the column climbs (as filmed)
    dict(v='new', k=0, pic=(22.75, 29.9)),                     # "Her son, Pliny the Younger, is seventeen..."
    dict(v='film', a=43.95, b=54.35, pic=(43.95, 54.35)),      # p4: the admiral, the boy stays (as filmed)
    dict(v='new', k=1, pic=(54.95, 56.65)),                     # "His letters are..."; stops before the line runs off the tablet
]
CUT_MUSIC = {3}                                                 # a hard cut in time: the music crossfades here
STOP = {'a', 'the', 'of', 'to', 'is', 'an', 'made', 'and', 'that', 'his', 'her', 'who', 'in', 'like', 'he', 'are', 'at', 'on', 'would', 'will'}


def new_words(k):
    """Whisper words of new line k, mapped onto its voiced span (Whisper's chunk times are rough)"""
    ws = json.load(open(os.path.join(NEW, 'words.json')))['words']
    lines = json.load(open(os.path.join(NEW, 'lines.json')))
    n0 = sum(len(l['text'].split()) for l in lines[:k]); n = len(lines[k]['text'].split())
    ws = ws[n0:n0 + n]
    s0, s1 = NEW_SPANS[k]
    w0, w1 = ws[0][1], ws[-1][2]
    f = lambda x: s0 + (x - w0) * (s1 - s0) / (w1 - w0)
    return [(w[0], f(w[1]), f(w[2])) for w in ws]


def build_pieces():
    vo, _ = sf.read(os.path.join(SRC_DIR, 'voice_stem.wav'), dtype='float32')
    nw, nsr = sf.read(os.path.join(NEW, 'narration.wav'), dtype='float32')
    assert nsr == SR
    out, t = [], 0.0
    for i, p in enumerate(PIECES):
        if p['v'] == 'film':
            aud = vo[int(p['a'] * SR):int(p['b'] * SR)]
            words = [(w, x - p['a'], y - p['a']) for w, x, y in SH.words_between(p['a'], p['b'])]
            m0 = p['a']
        else:
            s0, s1 = NEW_SPANS[p['k']]
            a0 = s0 - 0.25
            aud = np.concatenate([nw[int(a0 * SR):int((s1 + TAIL) * SR)] * NEW_GAIN])
            words = [(w, x - a0, y - a0) for w, x, y in new_words(p['k'])]
            m0 = out[-1]['m0'] + out[-1]['dur'] if out else 0.0
        d = len(aud) / SR
        out.append(dict(i=i, t0=t, dur=d, aud=aud, words=words, pic=p['pic'], m0=m0))
        t += d
    return out, t


def caption_groups(ws, maxc=22):
    """split at punctuation first, then split long phrases into balanced parts that do not end on a small word"""
    L = lambda g: len(' '.join(x[0] for x in g))
    def split(g):
        import math, functools
        if L(g) <= maxc or len(g) < 2:
            return [g]
        k = math.ceil(L(g) / maxc)
        n = len(g)
        @functools.lru_cache(None)
        def best(i, parts):           # split g[i:] into `parts` groups: (cost, cuts)
            if parts == 1:
                c = L(g[i:])
                return ((c + (6 if n - i == 1 else 0)) if c <= maxc + 3 else 999, ())
            out = (10 ** 6, ())
            for j in range(i + 1, n - parts + 2):
                a = g[i:j]
                c = L(a) + (12 if a[-1][0].lower() in STOP else 0) + (6 if len(a) == 1 else 0)
                if L(a) > maxc + 3:
                    continue
                rest = best(j, parts - 1)
                tot = max(c, rest[0])
                if tot < out[0]:
                    out = (tot, (j,) + rest[1])
            return out
        cost, cuts = best(0, k)
        if cost > maxc + 2 and n > k:
            cost, cuts = min((cost, cuts), best(0, k + 1))
        if cost >= 10 ** 6:
            return [g]
        b = (0,) + cuts + (n,)
        return [g[x:y] for x, y in zip(b, b[1:])]
    phrases, cur = [], []
    for w in ws:
        cur.append(w)
        if w[0][-1] in '.?!,;:':
            phrases.append(cur); cur = []
    if cur:
        phrases.append(cur)
    groups = []
    for p in phrases:
        groups += split(p)
    return [(' '.join(x[0] for x in g), g[0][1], g[-1][2]) for g in groups]


def pic_time(pc, tc):
    u = (tc - pc['t0']) / pc['dur']
    a, b = pc['pic']
    return a + (b - a) * min(1.0, max(0.0, u))


def base_frame():
    fh = SH.font('EBGaramond[wght].ttf', 72, True)
    base = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(base)
    SH.centered(d, 245, HOOK[0], fh, INK)
    SH.centered(d, 325, HOOK[1], fh, INK)
    d.line([(W / 2 - 60, 425), (W / 2 + 60, 425)], fill=RED, width=4)
    assert max(d.textlength(h, font=fh) for h in HOOK) < 960
    return np.asarray(base, np.float32)


BASE = None
CAPS = None


def draw_caption(im, tc):
    dd = ImageDraw.Draw(im)
    for txt, a, b in CAPS:
        if a - 0.05 <= tc <= b + 0.15:
            fc = SH.font('EBGaramond[wght].ttf', 74, True)
            tw = dd.textlength(txt, font=fc)
            if tw > 760:
                fc = SH.font('EBGaramond[wght].ttf', int(74 * 760 / tw), True)
                tw = dd.textlength(txt, font=fc)
            cx = 510
            dd.rounded_rectangle([cx - tw / 2 - 26, 1392, cx + tw / 2 + 26, 1494], 16, fill=(250, 244, 230))
            dd.text((cx - tw / 2, 1396), txt, font=fc, fill=INK)
            return txt
    return None


def render(job):
    n, ft = job
    ink2.BOIL = n // 2
    fr = np.asarray(ink2.to_image(myth.frame_at(ft)).convert('RGB'), np.uint8)
    pic, y0, kind = SH.picture(fr, myth.shot_at(ft), ft, 470)
    img = SH.place(BASE, pic, y0)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    draw_caption(im, n / FPS)
    return n, np.asarray(im, np.uint8).tobytes(), (kind, y0, y0 + pic.shape[0])


def init(base, caps):
    global BASE, CAPS
    BASE, CAPS = base, caps
    myth.film()


CARD_LINES = [  # (y, text, font, size, bold); the rule is drawn with the third line
    (640, 'Full film:', 'EBGaramond-Italic[wght].ttf', 46, False),
    (710, 'Pompeii', 'EBGaramond[wght].ttf', 96, True),
    (830, 'The Last Day, Hour by Hour', 'EBGaramond[wght].ttf', 58, True),
    (975, 'Lost Worlds, on Glow Films', 'EBGaramond-Italic[wght].ttf', 46, False),
    (1060, 'Subscribe for more', 'EBGaramond-Italic[wght].ttf', 46, False),
]


def card_layers():
    """each line of the end card as its own (alpha mask, ink) layer, so the lines can come in one after another"""
    out = []
    for i, (y, txt, f, sz, b) in enumerate(CARD_LINES):
        m = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(m)
        fo = SH.font(f, sz, b)
        d.text(((W - d.textlength(txt, font=fo)) / 2, y), txt, font=fo, fill=255)
        col = INK
        if i == 2:
            rl = Image.new('L', (W, H), 0)
            ImageDraw.Draw(rl).line([(W / 2 - 60, 940), (W / 2 + 60, 940)], fill=255, width=4)
            out.append((np.asarray(m, np.float32)[..., None] / 255, INK))
            out.append((np.asarray(rl, np.float32)[..., None] / 255, RED))
            continue
        out.append((np.asarray(m, np.float32)[..., None] / 255, col))
    return out


def end_card():
    img = np.zeros((H, W, 3), np.float32) + np.array(PAPER, np.float32)
    for m, col in card_layers():
        img = img * (1 - m) + np.array(col, np.float32) * m
    return Image.fromarray(img.astype(np.uint8))


def ending_frames(last, fps=FPS):
    """the smooth ending (Dec 23, his note: the card came too suddenly): the picture (and hook) ease out to plain paper
    over FADE s while the card's lines come in one after another, then the whole card holds"""
    layers = card_layers()
    paper = np.zeros((H, W, 3), np.float32) + np.array(PAPER, np.float32)
    lastf = last.astype(np.float32)
    nfr = int(round((FADE + CARD_IN + CARD_HOLD) * fps))
    ease = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else x * x * (3 - 2 * x)
    for j in range(nfr):
        t = j / fps
        img = lastf * (1 - ease(t / FADE)) + paper * ease(t / FADE)
        for i, (m, col) in enumerate(layers):
            a = ease((t - (0.35 + 0.22 * i)) / 0.45)          # first line starts as the picture is half gone
            if a > 0:
                img = img * (1 - m * a) + np.array(col, np.float32) * (m * a)
        yield np.clip(img, 0, 255).astype(np.uint8)


def main():
    pcs, dur = build_pieces()
    caps, said = [], []
    for pc in pcs:
        caps += [(t, a + pc['t0'], b + pc['t0']) for t, a, b in caption_groups(pc['words'])]
        said += [w[0] for w in pc['words']]
    END = HOLD + FADE + CARD_IN + CARD_HOLD
    total = dur + END
    assert total < 55.0, total
    base = base_frame()
    nv = int(round(dur * FPS))
    nf = nv + int(round(HOLD * FPS))
    jobs = []
    for n in range(nf):
        tc = n / FPS
        pc = next(p for p in pcs if p['t0'] <= tc < p['t0'] + p['dur'] + 1e-9) if tc < dur else pcs[-1]
        ft = pic_time(pc, tc)
        if tc >= dur:                   # the hold: the hand stays (only the ink's own shimmer moves); the line must not start running off the tablet
            ft = pcs[-1]['pic'][1]
        jobs.append((n, ft))
    tmp = os.path.join(OUT, 'short1.raw.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                            '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    facts = {}
    with Pool(os.cpu_count() or 2, initializer=init, initargs=(base, caps)) as pool:
        for n, b, (kind, y0, y1) in pool.imap(render, jobs, chunksize=4):
            enc.stdin.write(b)
            last = b
            facts[kind] = (y0, y1)
            if n % 120 == 0:
                print(f'{n}/{nf}', flush=True)
    for fr in ending_frames(np.frombuffer(last, np.uint8).reshape(H, W, 3)):
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    # sound: voice pieces in a row; music from the film's stem, continuing where the film's voice was replaced
    mu, _ = sf.read(os.path.join(SRC_DIR, 'music_stem.wav'), dtype='float32')
    n = int(round(total * SR)); k = int(round(dur * SR))
    vv = np.zeros(n, np.float32); mm = np.zeros((n, 2), np.float32); xf = int(0.25 * SR)
    for j, pc in enumerate(pcs):
        p0 = int(round(pc['t0'] * SR)); L = len(pc['aud'])
        vv[p0:p0 + L] += pc['aud'][:n - p0]
        last = j == len(pcs) - 1
        L2 = (n - p0) if last else L
        if j + 1 < len(pcs) and (j + 1) in CUT_MUSIC:
            L2 = L + xf
        m0 = int(pc['m0'] * SR)
        ms = mu[m0:m0 + L2].copy()
        if j in CUT_MUSIC:
            ms[:xf] *= np.linspace(0, 1, xf)[:, None]
        if j + 1 in CUT_MUSIC:
            ms[-xf:] *= np.linspace(1, 0, xf)[:, None]
        mm[p0:p0 + len(ms)] += ms[:n - p0]
    tail = np.ones(n, np.float32)
    # after the last word the music lifts a little (+3 dB over 1 s), carries under the fade and the card, and settles
    # to silence with a slow cosine over the last 2.4 s (no stop)
    up = int(1.0 * SR); tail[k:k + up] = np.linspace(1, 10 ** (3 / 20), up)
    tail[k + up:] = 10 ** (3 / 20)
    fo = int(2.4 * SR); tail[n - fo:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, fo)))
    fi = int(0.6 * SR); tail[:fi] *= np.linspace(0, 1, fi)
    out = mm * tail[:, None] + vv[:, None]
    wav = os.path.join(OUT, 'short1.wav')
    sf.write(wav, out, SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', SH.loudnorm_filter(wav, -16, -2.4, 7, pre='acompressor=threshold=-24dB:ratio=2:attack=20:release=250'),
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart',
                    os.path.join(OUT, 'short1.mp4')], check=True)
    os.remove(tmp); os.remove(wav)
    # cover: the hook over the terrace, the cloud spread like a pine, mother, uncle and the boy
    init(base, [])
    _, b, _ = render((0, 25.5))
    Image.frombytes('RGB', (W, H), b).save(os.path.join(OUT, 'cover.jpg'), quality=92)
    open(os.path.join(OUT, 'short1.txt'), 'w').write('Narration of this Short, as read:\n\n' + ' '.join(said) + '\n')
    open(os.path.join(OUT, 'captions.txt'), 'w').write(
        '\n'.join(f'{a:6.2f}-{b:6.2f}  {t}' for t, a, b in caps) + '\n')
    info = dict(name='short1', title=TITLE, hook=HOOK, seconds=round(total, 2), under_60=total < 60,
                end_card_s=END, layout=facts, pieces=[dict(i=p['i'], t0=round(p['t0'], 2), dur=round(p['dur'], 2),
                                                           pic=p['pic']) for p in pcs])
    json.dump(info, open(os.path.join(OUT, 'short1.json'), 'w'), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == '__main__':
    main()

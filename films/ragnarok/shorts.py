"""The three vertical Shorts of Myths in Ink film 2 (Ragnarok), cut from the finished film (no new drawing).
Film 2: a Short can join several stretches of the film (segs), as plan section 7 asks.

  python3 shorts.py FILM_OUT_DIR      (the folder finish.py wrote: film.mp4, voice_stem.wav, music_stem.wav)
Writes short1.mp4, short2.mp4, short3.mp4 (1080x1920, under 60 s) and shorts.json (ranges and layout facts).
Layout on the 1080x1920 frame: hook text in the top band (y 250-400), the film's picture in the middle (a centre crop for
drawn scenes, the whole width for cards and maps), the spoken words as large captions under the picture (y 1380-1490),
all inside the phone's safe area (12% top, 22% bottom); a 3 s end card.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'src'))
import myth

D = sys.argv[1] if len(sys.argv) > 1 else '.'      # devtools/short_preview.py imports this file
T = myth.timing()
F = myth.film()
SR = 48000
FPS = 24
W, H = 1080, 1920
PAPER = (241, 230, 208)
INK = (43, 29, 20)
RED = (47, 107, 79)      # film 2 accent: mistletoe green
FD = os.path.join(HERE, 'fonts')



def loudnorm_filter(path, I, TP, LRA, pre=''):
    """two-pass loudnorm: measure first, then a linear gain to exactly I LUFS (single-pass loudnorm undershoots on
    quiet, dynamic mixes). pre: filters to run before it (the same in both passes)."""
    import json as _json, subprocess as _sp
    f = (pre + ',' if pre else '') + f'loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json'
    err = _sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', f, '-f', 'null', '-'],
                  capture_output=True, text=True).stderr
    m = _json.loads(err[err.rfind('{'):err.rfind('}') + 1])
    return ((pre + ',' if pre else '') + f'loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={m["input_i"]}:'
            f'measured_TP={m["input_tp"]}:measured_LRA={m["input_lra"]}:measured_thresh={m["input_thresh"]}:'
            f'offset={m["target_offset"]}:linear=true,aresample=48000')

def font(name, size, bold=False):
    f = ImageFont.truetype(os.path.join(FD, name), size)
    if bold:
        try:
            f.set_variation_by_name('SemiBold')
        except Exception:
            pass
    return f


SHORTS = [
    dict(name='short1', hook=['THE GODS', 'WERE TOLD'], sub=None,
         segs=[(T.ps(1) - 0.3, T.pe(2) + 0.5), (T.ps(75) - 0.2, T.pe(75) + 0.6)], last_part=75,
         title='Odin knew exactly how he would die',
         # the opening of shot 001 is the gate still inking in on dark paper: hold the finished cover (with a slow
         # push) through "Odin, chief of the Norse gods" and dissolve to the live drawing once the set is up (fix 2)
         cover=3.9, dissolve=0.7, push=0.05),
    dict(name='short2', hook=['THE WOLF', 'AND THE SUN'], sub=None,
         segs=[(T.ps(31) - 0.3, T.pe(32) + 0.5), (T.ps(66) - 0.2, T.pe(66) + 0.6)], last_part=66,
         title='The wolf that swallows the sun'),
    dict(name='short3', hook=['TWO PEOPLE', 'SURVIVE RAGNAROK'], sub=None,
         segs=[(T.ps(50) - 0.3, T.pe(50) + 0.5), (T.ps(64) - 0.2, T.pe(65) + 0.6)], last_part=65,
         title='Two people survive Ragnarok'),
]
END = 3.0
COVER = 1.2          # seconds the finished first picture shows before the live drawing
WIDE_WORDS = ('card', 'quote', 'map', 'table', 'count', 'timeline', 'wheel', 'calendar', 'tree', 'ticks', 'lines',
              'book', 'desk', 'frieze', 'title', 'leaf', 'table', 'roundel')


# shots whose drawing spreads across the whole frame (roundels in a row, a procession), and every shot with a quote
# line, a table or labels near the frame's edges: show them whole (fix 2: 065 table, 066/103/614 quote lines)
WIDE_SHOTS = ('039 ', '601 ', '602 ', '605 ', '606 ', '065 ', '066 ', '103 ', '610 ', '614 ')

# Crop table (fix 2), by shot number: (cw, cx). The tall window shows a cw x 1080 piece of the 1920x1080 frame centred
# on film x = cx. cw 933 fills the 1080x1250 window; a wider cw (a 'mid' crop) is scaled to 1080 wide and so is shorter,
# for a pair of subjects that 933 px cannot hold. cx may be a list of (fraction of the shot, cx) keys: the window then
# follows the subject with an eased pan (fractions, not seconds, so the keys survive the real-voice retiming).
# Subject spans were read off film frames (films/ragnarok/devtools/short_preview.py --raw).
CROP = {
    '001': (1300, [(0.0, 900), (0.45, 820), (1.0, 720)]),  # gate, the rider coming in; horse 77-500, Odin 480-615, Seeress 1150-1270
    '002': (1200, [(0.0, 800), (0.25, 860), (0.55, 950), (0.85, 1180), (1.0, 1230)]),   # Odin and the Seeress, camera pans
    '703': (1400, 950),             # Odin rides (horse 115-940), the label line 650-1595, the wolf comes in at the right
    '062': (933, 1040),             # maiden and sun 1110-1470; the wolf runs in from the left
    '063': (1500, [(0.0, 1170), (0.48, 1170), (0.68, 750), (1.0, 750)]),   # jaws on the sun, then the moon (180-300)
    '064': (933, 1000),             # the houses under the stars
    '613': (1150, 780),             # wolf 250-595, the sun pair 825-1150, the daughter-sun 1040-1290
    '102': (933, 1060),             # Surt 790-1115 and his sword swung down to 1460
    '609': (1050, 1060),            # Lif and Lifthrasir 840-1100, their name labels 660-1460
    '611': (933, 1000),             # leaf, dew drop 1012-1080, fingertips to 1290
    '612': (1480, [(0.0, 900), (0.4, 900), (0.6, 1170), (1.0, 1170)]),     # the pair (564-920), then the many to 1905
}
TALL_W = 933


def _ease(keys, f):
    if not isinstance(keys, (list, tuple)):
        return float(keys)
    if f <= keys[0][0]:
        return float(keys[0][1])
    for (f0, c0), (f1, c1) in zip(keys, keys[1:]):
        if f <= f1:
            x = (f - f0) / max(1e-9, f1 - f0)
            x = x * x * (3 - 2 * x)
            return c0 + (c1 - c0) * x
    return float(keys[-1][1])


def layout(shot, t=None):
    """(kind, cx, cw) for a shot at film time t: 'wide' shows the whole frame; 'tall' a 933-wide crop; 'mid' a wider
    crop for a pair of subjects. cx is the crop's centre in film pixels."""
    nm = shot.name.lower()
    if nm.startswith(WIDE_SHOTS) or any(w in nm for w in WIDE_WORDS):
        return ('wide', 960, 1920)
    cw, keys = CROP.get(shot.name[:3], (TALL_W, 960))
    f = 0.0
    if t is not None:
        f = min(1.0, max(0.0, (t - shot.start) / max(1e-6, (shot.end or shot.start + 5) - shot.start)))
    cx = _ease(keys, f)
    cx = min(1920 - cw / 2, max(cw / 2, cx))
    return ('tall' if cw <= TALL_W else 'mid', cx, cw)


def picture(fr, shot, t, pic_top, zoom=1.0):
    """the film frame fr (1080x1920x3 uint8) cut and scaled for the Short: (picture float32, y0 on the Short, kind)"""
    kind, cx, cw = layout(shot, t)
    if kind == 'wide':
        src, size, y0 = fr, (1080, 608), pic_top + 140
        if zoom != 1.0:
            src = _zoomed(fr, 960, 1920, zoom)
    else:
        # film 2 (critique 1): a taller picture, 1080x1250 from a 933-wide crop, so figures are not specks; the captions
        # sit on the picture's lower part (their box is opaque paper). A 'mid' crop is shorter and sits centred where
        # the wide picture would.
        h = 1250 if cw <= TALL_W else int(round(1080 * 1080 / cw))
        src = _zoomed(fr, cx, cw, zoom)
        size, y0 = (1080, h), max(pic_top, pic_top + 444 - h // 2)
    pic = np.asarray(Image.fromarray(src).resize(size, Image.LANCZOS), np.float32)
    return pic, y0, kind


def _zoomed(fr, cx, cw, zoom):
    """the cw x 1080 piece of fr centred on cx, or with zoom > 1 its middle 1/zoom (a push in)"""
    w, h = cw / zoom, 1080 / zoom
    x0 = int(round(min(1920 - w, max(0, cx - w / 2))))
    y0 = int(round((1080 - h) / 2))
    return np.ascontiguousarray(fr[y0:y0 + int(round(h)), x0:x0 + int(round(w))])


def place(base_arr, pic, y0):
    img = base_arr.copy()
    h = pic.shape[0]
    m = soft_mask(1080, h)[..., None]
    img[y0:y0 + h] = img[y0:y0 + h] * (1 - m) + pic * m
    return img


def words_between(a, b):
    return [(myth.shown(w[0]), T.v(w[1]), T.v(w[2])) for w in T.W if a <= T.v(w[1]) < b]


def caption_groups(ws):
    out, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        txt = ' '.join(x[0] for x in cur)
        nxt = ws[i + 1][0] if i + 1 < len(ws) else ''
        # a short word that closes the phrase ("hall,") stays with it rather than opening the next caption alone
        if nxt and nxt[-1] in '.?!,;:' and len(nxt) <= 7 and len(cur) <= 5 and len(txt) + 1 + len(nxt) <= 38 \
                and w[0][-1] not in '.?!,;:':
            continue
        if len(cur) >= 5 or w[0][-1] in '.?!,;:' or len(txt) > 24:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return [(' '.join(x[0] for x in g), g[0][1], g[-1][2]) for g in out]


def frames(path, t0, dur):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', path, '-t', f'{dur:.3f}', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-r', str(FPS), '-'], stdout=subprocess.PIPE)
    n = 1920 * 1080 * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(1080, 1920, 3)
    p.wait()


def soft_mask(w, h, edge=26):
    m = np.ones((h, w), np.float32)
    r = np.linspace(0, 1, edge, dtype=np.float32)
    m[:edge] *= r[:, None]; m[-edge:] *= r[::-1, None]
    m[:, :edge] *= r[None, :]; m[:, -edge:] *= r[None, ::-1]
    return m


def centered(d, y, txt, f, fill):
    w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, y), txt, font=f, fill=fill)


def plan(S):
    """everything a Short's frames need, built once: captions on its own clock, the base frame (hook text), the cover"""
    segs = S['segs']
    t0 = segs[0][0]
    caps, off = [], 0.0                       # captions on the Short's own clock
    for a, b in segs:
        caps += [(txt, x - a + off, y - a + off) for txt, x, y in caption_groups(words_between(a, b))]
        off += b - a
    fh, fsub = font('EBGaramond[wght].ttf', 72, True), font('EBGaramond-Italic[wght].ttf', 34)
    base = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(base)
    centered(d, 245, S['hook'][0], fh, INK)
    centered(d, 325, S['hook'][1], fh, INK)
    d.line([(W / 2 - 60, 425), (W / 2 + 60, 425)], fill=RED, width=4)
    if S['sub']:
        centered(d, 440, S['sub'], fsub, INK)
    # no channel name on the frame: the Shorts player already shows it, and both top and bottom bands sit under the
    # player's own buttons (Gemini, builds 9 and 10)
    # cover: a Short's first second shows its first picture finished (a scroller decides in that second); the live
    # drawing takes over at S['cover'] (default COVER), through a short dissolve
    first = myth.shot_at(t0 + 0.4)
    t_cov = min(segs[0][1] - 0.5, (first.end or t0 + 6) - 0.25)
    if layout(first)[0] == 'wide':
        # a card or table that builds up is the point of its opening: no finished cover (Gemini read it as a flash)
        t_cov = None
    return dict(segs=segs, caps=caps, base_arr=np.asarray(base, np.float32), pic_top=500 if S['sub'] else 470,
                fcap=font('EBGaramond[wght].ttf', 74, True), t_cov=t_cov, cover=S.get('cover', COVER),
                dissolve=S.get('dissolve', 0.25), push=S.get('push', 0.0), facts={})


def short_frame(P, t, tc, fr, cover_fr=None):
    """one 1080x1920 frame of a Short: t is the film time of fr, tc the Short's own clock (captions follow it)"""
    def placed(frame, ft, zoom=1.0):
        pic, y0, kind = picture(frame, myth.shot_at(ft), ft, P['pic_top'], zoom)
        P['facts'][kind] = (y0, y0 + pic.shape[0])
        return place(P['base_arr'], pic, y0)
    if cover_fr is not None and tc < P['cover']:
        a = min(1.0, max(0.0, (tc - (P['cover'] - P['dissolve'])) / max(1e-6, P['dissolve'])))
        zoom = 1.0 + P['push'] * (1.0 - tc / P['cover'])           # a slow pull back to the film's own framing
        img = placed(cover_fr, P['t_cov'], zoom)
        if a > 0:
            img = img * (1 - a) + placed(fr, t) * a
    else:
        img = placed(fr, t)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    dd = ImageDraw.Draw(im)
    for txt, a, b in P['caps']:
        if a - 0.05 <= tc <= b + 0.15:
            fc = P['fcap']
            tw = dd.textlength(txt, font=fc)
            if tw > 990:                       # a long group: shrink to fit rather than run off the frame
                fc = font('EBGaramond[wght].ttf', int(74 * 990 / tw), True)
                tw = dd.textlength(txt, font=fc)
            dd.rounded_rectangle([(W - tw) / 2 - 26, 1392, (W + tw) / 2 + 26, 1494], 16, fill=(250, 244, 230))
            dd.text(((W - tw) / 2, 1396), txt, font=fc, fill=INK)
            break
    return im


def end_card():
    fend1, fend2 = font('EBGaramond-Italic[wght].ttf', 46), font('EBGaramond[wght].ttf', 80, True)
    end = Image.new('RGB', (W, H), PAPER)
    de = ImageDraw.Draw(end)
    centered(de, 700, 'Full film:', fend1, INK)
    centered(de, 770, 'Ragnarok,', fend1, INK)
    centered(de, 830, 'the whole story', fend1, INK)
    de.line([(W / 2 - 60, 930), (W / 2 + 60, 930)], fill=RED, width=4)
    centered(de, 975, 'Myths in Ink', fend2, INK)
    centered(de, 1085, 'Subscribe for more', fend1, INK)
    return end


def make(S):
    segs = S['segs']
    t0, t1 = segs[0][0], segs[-1][1]
    dur = sum(b - a for a, b in segs)
    P = plan(S)
    tmp = os.path.join(D, S['name'] + '.raw.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', tmp],
                           stdin=subprocess.PIPE)
    t_cov = P['t_cov']
    cover = next(frames(os.path.join(D, 'film.mp4'), t_cov, 0.2)) if t_cov is not None else None
    def seg_frames():
        off = 0.0
        for a, b in segs:
            for j, fr in enumerate(frames(os.path.join(D, 'film.mp4'), a, b - a)):
                yield a + j / FPS, off + j / FPS, fr
            off += b - a
    for t, tc, fr in seg_frames():     # t: film time; tc: the Short's clock (captions follow it)
        im = short_frame(P, t, tc, fr, cover)
        enc.stdin.write(np.asarray(im, np.uint8).tobytes())
    facts = P['facts']
    # end card
    end = end_card()
    e = np.asarray(end, np.uint8).tobytes()
    for _ in range(int(END * FPS)):
        enc.stdin.write(e)
    enc.stdin.close(); enc.wait()
    # sound: voice + music from the film's stems, music carries on under the end card and fades out
    import soundfile as sf
    v, _ = sf.read(os.path.join(D, 'voice_stem.wav'), dtype='float32')
    mu, _ = sf.read(os.path.join(D, 'music_stem.wav'), dtype='float32')
    # voice and music joined segment by segment (the music gets a short crossfade at each join); after the last
    # segment the music runs on under the end card
    k = int(round(dur * SR)); n = k + int(END * SR)
    vv = np.zeros(n, np.float32); mm = np.zeros((n, 2), np.float32); pos = 0; xf = int(0.25 * SR)
    for si, (a, b) in enumerate(segs):
        a0, a1 = int(a * SR), int(b * SR)
        L = min(a1 - a0, n - pos)
        seg = v[a0:a0 + L]; vv[pos:pos + len(seg)] = seg
        L2 = (n - pos) if si == len(segs) - 1 else L
        ms = mu[a0:a0 + L2].copy()
        if si > 0 and len(ms) > xf:                  # fade the new music in over the old one's tail
            ms[:xf] *= np.linspace(0, 1, xf)[:, None]
        if si < len(segs) - 1 and len(ms) > xf:
            ms[-xf:] *= np.linspace(1, 0, xf)[:, None]
        mm[pos:pos + len(ms)] += ms
        pos += L
    tail = np.ones(n, np.float32)
    tail[k:] = 10 ** (6 / 20) * np.linspace(1, 0, n - k)          # music lifts a little, then fades out on the end card
    fi = int(0.6 * SR); tail[:fi] *= np.linspace(0, 1, fi)
    out = mm * tail[:, None] + vv[:, None]
    fo = int(0.12 * SR); out[k - fo:k, :] *= 1  # voice already ends in a pause
    wav = os.path.join(D, S['name'] + '.wav')
    sf.write(wav, out, SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', loudnorm_filter(wav, -16, -2.4, 7, pre='acompressor=threshold=-24dB:ratio=2:attack=20:release=250'),
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart',
                    os.path.join(D, S['name'] + '.mp4')], check=True)
    os.remove(tmp); os.remove(wav)
    open(os.path.join(D, S['name'] + '.txt'), 'w').write('Narration of this Short, as read:\n\n' + ' '.join(w[0] for a, b in segs for w in words_between(a, b)) + '\n')
    voiced = T.k_real >= S['last_part']
    return dict(name=S['name'], title=S['title'], voiced=voiced, film_from=round(t0, 2), film_to=round(t1, 2),
                seconds=round(dur + END, 2), hook=S['hook'], layout=facts)


if __name__ == '__main__':
    info = [make(S) for S in SHORTS]
    json.dump(info, open(os.path.join(D, 'shorts.json'), 'w'), indent=1)
    print(json.dumps(info, indent=1))

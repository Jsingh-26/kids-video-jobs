"""Finish Lost Worlds film 1 (Pompeii: The Last Day, Hour by Hour): the sound (voice + a ducked music bed) on the drawn
picture, captions, YouTube chapters, and the chapter clips Gemini reviews. (The title card, the hour cards and the end
card are drawn by the chapter modules: ch0 the title card, each chapter its hour card, chend the end card.)

  python3 finish.py CHUNKS_DIR OUT_DIR
CHUNKS_DIR holds chunk_000.mp4, chunk_001.mp4 ... (render.py chunk). Writes OUT_DIR/film.mp4, captions.en.srt,
chapters.txt, mix.wav (the final sound, for the Shorts), clips/NN-name.mp4 + clips/NN-name.txt (script for each clip).
Music: Kevin MacLeod (incompetech.com), CC BY 4.0, joined from music/km-*.mp3.part* (credits in CREDITS.md and the
description, written by package.py from BEDS below), the same licence-safe library approach as the channel's other long films.
"""
import glob, json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'src'))
import myth

SR = 48000
T = myth.timing()
CH, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
DUR = T.DUR
NS = int(round(DUR * SR))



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

def run(*a):
    subprocess.run(list(a), check=True)


def decode(path, ch=2):
    """any audio file -> float32 (n, ch) at SR"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()


def lufs(x):
    import pyloudnorm as pyln
    return pyln.Meter(SR).integrated_loudness(x if x.ndim == 2 else x[:, None])


# ------------------------------------------------------------------ voice, laid on the film's timeline
vw = os.path.join(ROOT, 'audio', 'lw-pompeii.wav')
if not os.path.exists(vw):
    vw = os.path.join(ROOT, 'audio', 'lw-pompeii-partial.wav')
voice_n = decode(vw, 1)[:, 0]                  # narration time
voice = np.zeros(NS, np.float32)
# narration time n -> film time v(n): piecewise shift; copy each stretch between gap points
cuts = [0.0] + [at for (at, g) in T.gaps] + [len(voice_n) / SR]
for a, b in zip(cuts, cuts[1:]):
    if b <= a:
        continue
    i0, i1 = int(a * SR), min(len(voice_n), int(b * SR))
    j0 = int(round(T.v(a + 1e-6) * SR))
    n = min(i1 - i0, NS - j0)
    if n > 0:
        voice[j0:j0 + n] = voice_n[i0:i0 + n]
g = 10 ** ((-17.0 - lufs(voice[:, None])) / 20)
voice *= g
print(f'voice: {os.path.basename(vw)}, {len(voice_n) / SR:.1f} s of narration on a {DUR:.1f} s film')

# ------------------------------------------------------------------ music bed, chapter by chapter
BEDS = [  # (from film time, pieces in order) - Lost Worlds film 1 (Pompeii): the light goes with the day (script 5a)
    (0.0, ['km-heart-of-nowhere']),                                       # cold open + title: the cloud over the bay
    (T.card_start(6), ['km-teller-of-the-tales', 'km-suonatore-di-liuto']),  # I the day before: a lute, an ordinary town
    (T.card_start(22), ['km-ossuary-6-air']),                             # II the seventh hour: the grey comes down
    (T.card_start(36), ['km-echoes-of-time-v2']),                         # III the admiral sails toward it: dusk
    (T.card_start(51), ['km-dark-times']),                                # IV the night of stones
    (T.card_start(61), ['km-lost-time', 'km-long-note-four']),            # V dawn: the surges
    (T.card_start(76), ['km-lightless-dawn', 'km-night-vigil']),          # VI the boy on the road
    (T.card_start(87), ['km-decline']),                                   # VII which day was it?
    (T.ps(myth.HANDOFF) - 0.5, ['km-angevin']),                           # hand-off to the Bronze Age Collapse
]
_cache = {}


def piece(name):
    if name not in _cache:
        parts = sorted(glob.glob(os.path.join(ROOT, 'music', name + '.mp3.part*')), key=lambda p: int(p.rsplit('part', 1)[1]))
        tmp = os.path.join(OUT, name + '.mp3')
        with open(tmp, 'wb') as fh:
            for p in parts:
                fh.write(open(p, 'rb').read())
        x = decode(tmp, 2)
        os.remove(tmp)
        x *= 10 ** ((-20.0 - lufs(x)) / 20)
        _cache[name] = x
    return _cache[name]


def xjoin(a, b, sec):
    n = min(int(sec * SR), len(a), len(b))
    w = np.linspace(0, 1, n, dtype=np.float32)[:, None]
    return np.concatenate([a[:-n], a[-n:] * (1 - w) + b[:n] * w, b[n:]])


music = np.zeros((NS, 2), np.float32)
XF = 3.0
for k, (t0, names) in enumerate(BEDS):
    t1 = BEDS[k + 1][0] if k + 1 < len(BEDS) else DUR
    need = int((t1 - t0 + XF) * SR) + SR
    bed = piece(names[0])
    i = 1
    while len(bed) < need:
        bed = xjoin(bed, piece(names[i % len(names)]), 4.0)
        i += 1
    bed = bed[:need].copy()
    fi = int((2.0 if k == 0 else XF) * SR)
    bed[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    fo = int(XF * SR) if k + 1 < len(BEDS) else int(6.0 * SR)
    end = int((t1 - t0 + (XF if k + 1 < len(BEDS) else 0)) * SR)
    end = min(end, len(bed))
    bed[end - fo:end] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
    bed[end:] = 0
    j0 = int((t0 - (0 if k == 0 else XF / 2)) * SR)
    j0 = max(0, j0)
    n = min(len(bed), NS - j0)
    music[j0:j0 + n] += bed[:n]

# duck under the voice: -15 dB while speaking, -6 dB in pauses longer than a breath
hop = int(0.05 * SR)
env = np.array([np.sqrt((voice[i:i + hop] ** 2).mean() + 1e-12) for i in range(0, NS, hop)])
speech = (20 * np.log10(env + 1e-9) > -45).astype(np.float32)
# hold: a pause shorter than 1.2 s still counts as speech
run_, out_ = 0, speech.copy()
for i in range(len(speech)):
    if speech[i]:
        if 0 < run_ < 24:
            out_[i - run_:i] = 1
        run_ = 0
    else:
        run_ += 1
gate = np.zeros_like(out_)
a_up, a_dn = 1 - np.exp(-1 / (0.15 / 0.05)), 1 - np.exp(-1 / (0.9 / 0.05))
g_ = 0.0
for i in range(len(out_)):
    g_ += (out_[i] - g_) * (a_up if out_[i] > g_ else a_dn)
    gate[i] = g_
db = -6.0 + (-15.0 + 6.0) * gate
gain = np.repeat(10 ** (db / 20), hop)[:NS].astype(np.float32)
music *= gain[:, None]
import soundfile as sf
sf.write(os.path.join(OUT, 'music_stem.wav'), music, SR, subtype='FLOAT')   # stems for the Shorts
sf.write(os.path.join(OUT, 'voice_stem.wav'), voice, SR, subtype='FLOAT')

mix = music + voice[:, None]
mixw = os.path.join(OUT, 'mix_raw.wav')
import soundfile as sf
sf.write(mixw, mix, SR, subtype='FLOAT')
run('ffmpeg', '-v', 'error', '-y', '-i', mixw, '-af', loudnorm_filter(mixw, -14, -1.5, 11),
    '-c:a', 'pcm_s16le', os.path.join(OUT, 'mix.wav'))
os.remove(mixw)

# ------------------------------------------------------------------ picture + sound
chunks = sorted(glob.glob(os.path.join(CH, 'chunk_*.mp4')))
with open(os.path.join(OUT, 'chunks.txt'), 'w') as fh:
    for c in chunks:
        fh.write(f"file '{os.path.abspath(c)}'\n")
run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(OUT, 'chunks.txt'), '-c', 'copy',
    os.path.join(OUT, 'picture.mp4'))
run('ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'picture.mp4'), '-i', os.path.join(OUT, 'mix.wav'),
    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-crf', '24',
    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart',
    os.path.join(OUT, 'film.mp4'))
os.remove(os.path.join(OUT, 'picture.mp4'))

# ------------------------------------------------------------------ captions (script words, voiced parts only)
def ts(t):
    t = max(0.0, t)
    return f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}'


CAPTION_SPELL = {}   # the voice script's plain spellings -> the printed ones
SMALL = {'a', 'an', 'the', 'of', 'to', 'in', 'on', 'and', 'or', 'but', 'for', 'at', 'by', 'with', 'from', 'her', 'his',
         'their', 'its', 'that', 'is', 'was', 'as', 'into'}
W = [[myth.shown(w[0])] + list(w[1:]) for w in T.W[:T.idx[T.k_real][1]]] if T.k_real else []   # captions in plain spellings
def _ends_sentence(w):
    return w[0][-1] in '.?!' or w[0].endswith('."')


def _left_in_sentence(i):
    # words after W[i] up to and including the end of its sentence
    n = 0
    for w in W[i + 1:]:
        n += 1
        if _ends_sentence(w):
            break
    return n


cues, cur = [], []
for i, w in enumerate(W):
    cur.append(w)
    text = ' '.join(x[0] for x in cur)
    left = _left_in_sentence(i)
    if _ends_sentence(w):
        cues.append(cur); cur = []
    elif left >= 4 and (len(text) > 74 or (w[0][-1] in ',;:' and len(text) > 40)):
        # never leaves the last word or three of a sentence to stand alone as a caption ("mother.", "for ever.")
        cues.append(cur); cur = []
if cur:
    cues.append(cur)


def _shown(ws):
    text = ' '.join(x[0] for x in ws)
    for plain, shown in CAPTION_SPELL.items():
        text = text.replace(plain, shown)
    return text


def _fits(ws):
    words = _shown(ws).split()
    return len(' '.join(words)) <= 42 or any(max(len(' '.join(words[:k])), len(' '.join(words[k:]))) <= 42
                                             for k in range(1, len(words)))


split = []
for c in cues:                   # a caption that can't make two lines of 42 becomes two captions
    todo = [c]
    while todo:
        c = todo.pop(0)
        if _fits(c) or len(c) < 2:
            split.append(c)
            continue
        ks = [k for k in range(1, len(c))
              if not any(p in ' '.join(x[0] for x in c[max(0, k - 2):k + 2]) and
                         p not in ' '.join(x[0] for x in c[:k]) and p not in ' '.join(x[0] for x in c[k:])
                         for p in CAPTION_SPELL)] or list(range(1, len(c)))
        k = min(ks, key=lambda k: abs(len(_shown(c[:k])) - len(_shown(c[k:]))) -
                (6 if c[k - 1][0][-1] in ',;:' else 0) + (30 if min(k, len(c) - k) < 3 else 0))
        todo[:0] = [c[:k], c[k:]]
cues = split
prev_b = -1.0
with open(os.path.join(OUT, 'captions.en.srt'), 'w') as fh:
    for i, c in enumerate(cues, 1):
        text = ' '.join(x[0] for x in c)
        for plain, shown in CAPTION_SPELL.items():
            text = text.replace(plain, shown)
        if len(text) > 42:          # two balanced lines, never ending the first on a little word, best after a comma
            words = text.split(); best = None
            for k in range(1, len(words)):
                a, b = ' '.join(words[:k]), ' '.join(words[k:])
                s = max(len(a), len(b)) + (14 if words[k - 1].lower() in SMALL else 0) - \
                    (8 if words[k - 1][-1] in ',;:' else 0) + (100 if max(len(a), len(b)) > 42 else 0)
                if best is None or s < best[0]:
                    best = (s, a + '\n' + b)
            text = best[1]
        a, b = T.v(c[0][1]), T.v(c[-1][2]) + 0.25
        need = max(0.85, len(text.replace('\n', ' ')) / 19.0)     # at least 0.8 s, and under 20 characters a second
        if i < len(cues):                       # two frames clear of the next caption
            nxt = T.v(cues[i][0][1])
            b = min(max(b, a + need), nxt - 0.084)
        if b - a < need:                        # still short: start it a little earlier, into the quiet before it
            a = max(prev_b + 0.084, b - need)
        prev_b = b
        fh.write(f'{i}\n{ts(a)} --> {ts(b)}\n{text}\n\n')

# ------------------------------------------------------------------ chapters (for the description) and review clips
def mmss(t):
    return f'{int(t // 60)}:{int(t % 60):02d}'


# YouTube chapter names (script section 8); the hour cards carry the same titles in capitals (cards.HOURS)
TITLES = {6: 'The Day Before', 22: 'The Seventh Hour', 36: 'The Admiral Sails Toward It', 51: 'The Night of Stones',
          61: 'Dawn', 76: 'The Boy on the Road', 87: 'Which Day Was It?'}
marks = [(0.0, 'The cloud')]
marks += [(T.card_start(k), t) for k, t in TITLES.items()]
marks += [(T.ps(myth.HANDOFF) - 0.5, 'Next: the Bronze Age Collapse')]          # a YouTube chapter without a card
open(os.path.join(OUT, 'chapters.txt'), 'w').write('\n'.join(f'{mmss(t)} {n}' for t, n in marks) + '\n')

cd = os.path.join(OUT, 'clips'); os.makedirs(cd, exist_ok=True)
bounds = [0.0] + [T.card_start(k) for k in sorted(TITLES)] + [DUR]
names = ['00-cold-open'] + [f'{i + 1:02d}-' + re.sub(r'[^a-z]+', '-', TITLES[k].lower()).strip('-') for i, k in enumerate(sorted(TITLES))]
part_ranges = [(1, 5)] + [(k, (sorted(TITLES) + [T.n + 1])[i + 1] - 1) for i, k in enumerate(sorted(TITLES))]
for (a, b), nm, (p0, p1) in zip(zip(bounds, bounds[1:]), names, part_ranges):
    if p1 > T.k_real:
        nm += '-novoice'          # not voiced yet: built, but not sent to Gemini
    run('ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-i', os.path.join(OUT, 'film.mp4'), '-t', f'{b - a:.3f}',
        '-vf', 'scale=1280:720', '-c:v', 'libx264', '-preset', 'fast', '-crf', '26', '-c:a', 'aac', '-b:a', '128k',
        os.path.join(cd, nm + '.mp4'))
    txt = '\n\n'.join(open(os.path.join(ROOT, 'scripts', f'lw-pompeii-p{p}.txt')).read().strip() for p in range(p0, p1 + 1))
    open(os.path.join(cd, nm + '.txt'), 'w').write(f'Script for this part of the film (parts {p0}-{p1}), as read:\n\n{txt}\n'
                                                   f'\nThis clip starts at {mmss(a)} in the full film.\n')
print('finished', DUR, 's;', len(cues), 'caption cues')

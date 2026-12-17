"""Caption test for Lost Worlds film 1 (Pompeii), a copy of finish.py's caption step: the sound (voice + a ducked music bed) on the drawn picture, captions, chapters, and the
chapter clips Gemini reviews.

  python3 finish.py CHUNKS_DIR OUT_DIR
CHUNKS_DIR holds chunk_000.mp4, chunk_001.mp4 ... (render.py chunk). Writes OUT_DIR/film.mp4, captions.en.srt,
chapters.txt, mix.wav (the final sound, for the Shorts), clips/NN-name.mp4 + clips/NN-name.txt (script for each clip).
Music: Kevin MacLeod (incompetech.com), CC BY 4.0, joined from music/km-*.mp3.part* (credits in CREDITS.md).
"""
import glob, json, os, re, subprocess, sys
import numpy as np

HERE='/home/user/kids-video-jobs/films/pompeii'
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'src'))
import myth

SR=48000
T=myth.timing()
OUT='/tmp/ct'
os.makedirs(OUT,exist_ok=True)

def ts(t):
    t = max(0.0, t)
    return f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}'



CAPTION_SPELL = {'Evelyn White': 'Evelyn-White'}   # the voice script's plain spellings -> the printed ones
SMALL = {'a', 'an', 'the', 'of', 'to', 'in', 'on', 'and', 'or', 'but', 'for', 'at', 'by', 'with', 'from', 'her', 'his',
         'their', 'its', 'that', 'is', 'was', 'as', 'into'}
W = T.W[:T.idx[T.k_real][1]] if T.k_real else []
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
        need = max(0.8, len(text.replace('\n', ' ')) / 19.0)     # at least 0.8 s, and under 20 characters a second
        if i < len(cues):                       # two frames clear of the next caption
            nxt = T.v(cues[i][0][1])
            b = min(max(b, a + need), nxt - 0.084)
        if b - a < need:                        # still short: start it a little earlier, into the quiet before it
            a = max(prev_b + 0.084, b - need)
        prev_b = b
        fh.write(f'{i}\n{ts(a)} --> {ts(b)}\n{text}\n\n')


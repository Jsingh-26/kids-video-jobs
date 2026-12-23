"""Kokoro-82M narration for Ragnarok (Dec 17: he picked Kokoro George for Myths in Ink).
Setup from the voice test: kokoro 0.9.4 (misaki 0.9.4), hexgrad/Kokoro-82M, lang_code 'b', voice bm_george,
speed 0.9, 24 kHz mono; ffmpeg loudnorm I=-16 TP=-1.5 LRA=11 on each part.
  python3 kokoro_voice.py names OUT.txt     phonemes for every capitalised word (plain and respelt), in context
  python3 kokoro_voice.py parts A-B          voice parts A..B into audio/osiris/pN.wav
"""
import sys, os, re, glob, subprocess, json
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
import kokoro_text as KT
from kokoro import KPipeline

VOICE, SPEED, SR = 'bm_george', 0.9, 24000
P = KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M')


def names(out):
    words = set()
    for k in range(1, KT.n_parts() + 1):
        for t in (KT.plain(k), open(os.path.join(KT.ROOT, 'scripts', f'myths-osiris-p{k}.txt')).read()):
            words |= set(re.findall(r"\b([A-Z][a-zA-Z\-]+)", t))
    lines = []
    for w in sorted(words):
        ps = ' '.join(p for _, p, _ in P(f'They spoke of {w} again.', voice=VOICE))
        fx = KT.FIX.get(w)
        if fx:
            ps2 = ' '.join(p for _, p, _ in P(f'They spoke of [{w}](/{fx}/) again.', voice=VOICE))
            lines.append(f'{w:16s} {ps}    FIX -> {ps2}')
        else:
            lines.append(f'{w:16s} {ps}')
    open(out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


def part(k):
    text = KT.marked(k)
    paras = [p.strip() for p in text.split('\n\n') if p.strip()]
    out = []
    for i, para in enumerate(paras):
        out += [x.numpy() for _, _, x in P(' '.join(para.split()), voice=VOICE, speed=SPEED)]
        if i < len(paras) - 1:
            out.append(np.zeros(int(0.6 * SR), np.float32))
    a = np.concatenate(out)
    raw = f'/tmp/k{k}.wav'
    sf.write(raw, a, SR, subtype='PCM_16')
    o = os.path.join(KT.ROOT, 'audio', 'osiris', f'p{k}.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', o], check=True)
    print(f'p{k}: {len(a) / SR:.1f} s')


if __name__ == '__main__':
    if sys.argv[1] == 'names':
        names(sys.argv[2])
    else:
        ks = []                       # "1-82" or "2,3,25" or "2-4,25"
        for piece in sys.argv[2].split(','):
            a, _, b = piece.partition('-')
            ks += list(range(int(a), int(b or a) + 1))
        os.makedirs(os.path.join(KT.ROOT, 'audio', 'osiris'), exist_ok=True)
        for k in ks:
            part(k)

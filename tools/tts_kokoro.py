"""Backup narration with Kokoro-82M (Apache 2.0, runs on CPU, no key, no daily limit).

Used by narration.yml when engine is "kokoro", or when engine is "auto" and Gemini TTS fails (daily quota).
Usage: python3 tools/tts_kokoro.py SCRIPT.txt OUT.wav
Env: KOKORO_VOICE (default af_heart; also bf_emma, af_bella, bf_isabella; a blend like "af_heart:60,bf_emma:40"),
     KOKORO_SPEED (default 0.9, a calm storytelling pace), KOKORO_DIR (model cache).
Paragraphs (blank-line separated) get a 0.6 s pause between them. Output: 24 kHz mono 16-bit WAV, like tools/tts.py.
"""
import os, sys, urllib.request
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

BASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'


def files():
    d = os.environ.get('KOKORO_DIR', os.path.expanduser('~/.cache/kokoro'))
    os.makedirs(d, exist_ok=True)
    for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
        p = os.path.join(d, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(BASE + f, p + '.part'); os.replace(p + '.part', p)
    return os.path.join(d, 'kokoro-v1.0.onnx'), os.path.join(d, 'voices-v1.0.bin')


def voice(k, spec):
    if ':' not in spec and ',' not in spec:
        return spec
    parts = [x.split(':') for x in spec.split(',')]
    total = sum(float(w) for _, w in parts)
    return sum(k.get_voice_style(v) * (float(w) / total) for v, w in parts)


def main():
    text_path, out_path = sys.argv[1], sys.argv[2]
    k = Kokoro(*files())
    spec = os.environ.get('KOKORO_VOICE', 'af_heart')
    speed = float(os.environ.get('KOKORO_SPEED', '0.9'))
    lang = 'en-gb' if spec.startswith('b') else 'en-us'
    paras = [p.strip() for p in open(text_path, encoding='utf-8').read().split('\n\n') if p.strip()]
    out, sr = [], 24000
    for i, para in enumerate(paras):
        audio, sr = k.create(' '.join(para.split()), voice=voice(k, spec), speed=speed, lang=lang)
        out.append(audio)
        if i < len(paras) - 1:
            out.append(np.zeros(int(0.6 * sr), dtype=np.float32))
    a = np.concatenate(out)
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    sf.write(out_path, a, sr, subtype='PCM_16')
    print(f'Kokoro {spec}: {len(a) / sr:.1f} s -> {out_path}')


if __name__ == '__main__':
    main()

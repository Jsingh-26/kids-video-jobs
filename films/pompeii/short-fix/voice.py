"""Voice the Pompeii Short's two new lines (Astra fix round, Dec 23) in Kokoro George, the film's voice, with a pause
between lines; writes audio/pompeii-short/narration.wav, lines.json (start/end of each line) and words.json (Whisper)."""
import os, re, json, subprocess, numpy as np, soundfile as sf
from kokoro import KPipeline
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'audio', 'pompeii-short'); os.makedirs(OUT, exist_ok=True)
VOICE, SPEED, SR, GAP = 'bm_george', 0.85, 24000, 0.45
P = KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M')
lines = [l.strip() for l in open(os.path.join(HERE, 'lines.txt'), encoding='utf-8') if l.strip()]
out, t, spans = [np.zeros(int(0.25 * SR), np.float32)], 0.25, []
for i, l in enumerate(lines):
    a = np.concatenate([x.numpy() for _, _, x in P(l, voice=VOICE, speed=SPEED)])
    spans.append({'line': i + 1, 'text': re.sub(r'\[([^\]]+)\]\(/[^)]*/\)', r'\1', l), 'start': round(t, 3), 'end': round(t + len(a) / SR, 3)})
    out += [a, np.zeros(int(GAP * SR), np.float32)]; t += len(a) / SR + GAP
sf.write('/tmp/short_raw.wav', np.concatenate(out), SR, subtype='PCM_16')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/short_raw.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le', os.path.join(OUT, 'narration.wav')], check=True)
json.dump(spans, open(os.path.join(OUT, 'lines.json'), 'w'), indent=1)
for s in spans: print(f"{s['start']:6.2f}-{s['end']:6.2f}  {s['text']}")
print('total', round(t, 2), 's')

"""Join the narration parts into audio/wisdom-one-breath.wav: each part trimmed to its speech (a short margin kept),
the parts laid end to end with a natural paragraph pause. Run from the repo root."""
import numpy as np, soundfile as sf
PARTS = ['p1a', 'p1b', 'p2', 'p3', 'p4', 'p5a', 'p5b']
GAP = {'p1a': 0.9}          # after the hook a slightly longer breath; the film adds its own hold there too
out = []
for name in PARTS:
    x, sr = sf.read(f'audio/wisdom-one-breath-{name}.wav')
    env = np.sqrt(np.convolve(x ** 2, np.ones(240) / 240, 'same'))
    on = np.where(env > 10 ** (-42 / 20))[0]
    a, b = max(0, on[0] - int(0.08 * sr)), min(len(x), on[-1] + int(0.25 * sr))
    seg = x[a:b].copy()
    f = int(0.02 * sr)
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    out.append(seg)
    out.append(np.zeros(int(GAP.get(name, 0.75) * sr)))
    print(name, round((b - a) / sr, 2), 's')
y = np.concatenate(out[:-1])
# Gemini's take pauses up to two seconds inside a paragraph: cap any pause at 0.8 s (sentence ends keep a full breath)
env = np.sqrt(np.convolve(y ** 2, np.ones(240) / 240, 'same')) > 10 ** (-42 / 20)
keep = np.ones(len(y), bool)
i = 0
while i < len(y):
    if not env[i]:
        j = i
        while j < len(y) and not env[j]:
            j += 1
        if (j - i) / sr > 0.8 and i > 0 and j < len(y):
            cut = (j - i) - int(0.8 * sr)
            m = i + (j - i) // 2
            keep[m - cut // 2:m - cut // 2 + cut] = False
        i = j
    else:
        i += 1
y = y[keep]
import subprocess, tempfile, os
tmp = tempfile.mktemp(suffix='.wav')
sf.write(tmp, y.astype(np.float32), sr, subtype='FLOAT')
# a touch quicker (5 %, pitch kept): the take reads slower than the series' other films
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'atempo=1.05', '-ar', str(sr), '-c:a', 'pcm_s16le',
                'audio/wisdom-one-breath.wav'], check=True)
os.remove(tmp)
y, sr = sf.read('audio/wisdom-one-breath.wav')
print('total', round(len(y) / sr, 2), 's at', sr)

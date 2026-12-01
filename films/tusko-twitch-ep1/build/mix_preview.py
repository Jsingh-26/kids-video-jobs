"""TEMP sound for the draft preview only: the channel's earlier cartoon-chase music bed plus the existing
ElevenLabs cartoon effects, placed at the plan's sfx cues. The final film gets its own score and effects.
Usage: python3 mix_preview.py OUT.wav [FPS=60]"""
import os, re, subprocess, sys
import numpy as np
import wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import planload

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SR = 48000
GROUPS = {
    'boing': 'boing boink boooing snap-boing twang twang-slap rubbery zing boing-thud',
    'whoosh': 'whoosh zip fwip swish ice-slide skate shhk skid kiai achoo record-scratch',
    'pop': 'pop pfft pfff pf plop cork hic pumf pomf pbbbt tap click tick pluck gulp pat squeak squeak-squeak',
    'bonk': 'bonk thunk chop slap wood-block tom drum flam stomp bump flump slap-thud tusk crick crackle scrape '
            'squeak-flump squeak-splat tink',
    'spin': 'spin whirr rumble',
    'scurry': 'pitter-patter scamper',
    'twinkle': 'chime happy ding ting contented gong',
}
WORD2 = {w: g for g, ws in GROUPS.items() for w in ws.split()}
LEVEL = {'boing': 0.45, 'whoosh': 0.35, 'pop': 0.35, 'bonk': 0.45, 'spin': 0.3, 'scurry': 0.3, 'twinkle': 0.35}


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def main(out, fps=60):
    total = 6660 / 60.0
    N = int(total * SR)
    mix = np.zeros((N, 2))
    # music bed: take 1 then take 2, crossfaded at 88 s; quiet under the two planned silences
    m1 = load(os.path.join(REPO, 'music', 'jelly-beam-chase-suno-1.mp3'))
    m2 = load(os.path.join(REPO, 'music', 'jelly-beam-chase-suno-2.mp3'))
    x = int(88 * SR); fade = int(3 * SR)
    bed = np.zeros((N, 2))
    n1 = min(len(m1), x + fade, N)
    bed[:n1] += m1[:n1]
    g = np.ones(N); g[x:x + fade] = np.linspace(1, 0, fade); g[x + fade:] = 0
    bed *= g[:, None]
    n2 = min(len(m2), N - x)
    bed[x:x + n2] += m2[:n2] * (1 - g[x:x + n2])[:, None]
    env = np.ones(N)
    for a, b in ((3720, 3790), (5280, 5312)):                   # 'the wind stops', 'silence before the crack'
        ia, ib = int(a / 60 * SR), int(b / 60 * SR)
        env[ia:ib] = 0.15
    w = int(0.3 * SR)                                         # 0.3 s moving average (cumulative sum)
    c = np.concatenate([[0.0], np.cumsum(env)])
    lo = np.clip(np.arange(N) - w // 2, 0, N); hi = np.clip(np.arange(N) + w // 2, 0, N)
    env = (c[hi] - c[lo]) / np.maximum(hi - lo, 1)
    tail = int((6660 - 120) / 60 * SR)
    env[tail:] *= np.linspace(1, 0, N - tail)
    mix += bed * env[:, None] * 0.5
    # effects at the plan's cues
    sfx = {g: load(os.path.join(REPO, 'sfx', 'jelly-beam-chase', f'{g}.mp3')) for g in GROUPS}
    placed = 0
    for beat in planload.load():
        for key in beat.get('keys', []):
            if not isinstance(key, dict) or not key.get('sfx'):
                continue
            words = re.findall(r'[a-z][a-z\-]*', str(key['sfx']).lower())
            g = next((WORD2[w] for w in words if w in WORD2), None)
            if not g:
                continue
            i = int(key['f'] / 60 * SR)
            s = sfx[g][: int(1.2 * SR)]
            n = min(len(s), N - i)
            if n > 0:
                mix[i:i + n] += s[:n] * LEVEL[g]
                placed += 1
    peak = np.abs(mix).max()
    mix *= min(1.0, 0.89 / peak)
    pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2')
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print('wrote', out, round(total, 1), 's,', placed, 'effects')


if __name__ == '__main__':
    main(sys.argv[1])

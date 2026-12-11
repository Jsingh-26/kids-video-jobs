"""Sound for the pilot: narration on the timeline, two CC BY music beds (Kevin MacLeod), soft clicks.
Usage: python3 mix.py out.wav   (reads timeline.json; writes 48 kHz stereo, loudness-normalised to -14 LUFS)"""
import json, os, subprocess, sys, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'assets')
SR = 48000


def load(path, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


def place(buf, clip, at):
    i = int(at * SR)
    n = min(len(clip), len(buf) - i)
    if n > 0:
        buf[i:i + n] += clip[:n]


def fade(clip, fin, fout):
    n = len(clip)
    a, b = int(fin * SR), int(fout * SR)
    env = np.ones(n, np.float32)
    if a:
        env[:a] = np.linspace(0, 1, a)
    if b:
        env[-b:] = np.minimum(env[-b:], np.linspace(1, 0, b))
    return clip * env[:, None]


def main(out):
    tl = json.load(open(os.path.join(HERE, 'timeline.json')))
    total = tl['total']
    n = int(total * SR) + SR
    voice = np.zeros((n, 2), np.float32)
    for e in tl['beats']:
        v = load(os.path.join(A, 'voice', e['id'] + '.wav'))
        place(voice, v, e['voice_at'])
    # music: Wallpaper to the start of chapter 5, Airport Lounge to chapter 9, Wallpaper again to the end
    ch = {c['name']: c['start'] for c in tl['chapters']}
    c5 = tl['chapters'][4]['start']
    c9 = tl['chapters'][8]['start']
    music = np.zeros((n, 2), np.float32)
    w = load(os.path.join(A, 'music', 'wallpaper.mp3'))
    al = load(os.path.join(A, 'music', 'airport-lounge.mp3'))
    seg1 = w[:int((c5 + 2) * SR)]
    place(music, fade(seg1, 0.5, 4.0), 0)
    seg2 = al[:int((c9 - c5 + 4) * SR)]
    place(music, fade(seg2, 4.0, 4.0), c5 - 2)
    rest = total - (c9 - 2)
    seg3 = w[int(20 * SR):int((20 + rest) * SR)]
    place(music, fade(seg3, 4.0, 6.0), c9 - 2)
    # duck: music sits low under speech, rises a little in gaps and in the end hold
    speech = np.zeros(n, np.float32)
    for e in tl['beats']:
        a, b = int(e['voice_at'] * SR), int((e['voice_at'] + e['voice_len']) * SR)
        speech[a:b] = 1
    k = int(0.4 * SR)
    c = np.concatenate([[0.0], np.cumsum(speech, dtype=np.float64)])
    lo = np.clip(np.arange(n) - k // 2, 0, n); hi = np.clip(np.arange(n) + k // 2, 0, n)
    sm = ((c[hi] - c[lo]) / k).astype(np.float32)
    gain = db(-27) * sm + db(-19) * (1 - sm)
    music *= gain[:, None]
    # clicks
    sfx = np.zeros((n, 2), np.float32)
    clicks = sorted(glob.glob(os.path.join(A, 'sfx', '*.ogg')))
    if clicks:
        c = load(clicks[0]) * db(-14)
        for t in tl['clicks']:
            place(sfx, c, t)
    mix = voice + music + sfx
    tmp = out + '.raw.wav'
    import soundfile as sf
    sf.write(tmp, mix[:int(total * SR)], SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', str(SR),
                    '-c:a', 'pcm_s16le', out], check=True)
    os.remove(tmp)
    print('wrote', out, round(total, 1), 's', 'clicks', len(tl['clicks']), 'sfx files', len(clicks))


if __name__ == '__main__':
    main(sys.argv[1])

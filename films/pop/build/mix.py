"""POP! soundtrack: synthesized music bed (marimba/ukulele plucks, glockenspiel, soft bass) + effects from
sound_cues.json, all in code. Writes pop_mix.wav (48 kHz stereo)."""
import json, os, sys, math
import numpy as np
import wave
import sfx
from sfx import SR, mix_into, lp

HERE = os.path.dirname(os.path.abspath(__file__))
END = 54.0
N = int(END * SR)
music = np.zeros(N); fx = np.zeros(N)


def pluck(f, d=0.5, bright=1.0, decay=0.35):
    t = np.arange(int(d * SR)) / SR
    y = np.zeros_like(t)
    for h in range(1, 7):
        y += np.sin(2 * np.pi * f * h * t) * (bright ** (h - 1)) / h * np.exp(-t * (1 / decay) * (1 + 0.6 * (h - 1)))
    return y * np.minimum(1, t / 0.003)


def glock(f, d=0.8):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)) * np.exp(-t * 4)


def bass(f, d=0.4):
    t = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 5) * np.minimum(1, t / 0.01)


def hz(n):     # midi note to Hz
    return 440 * 2 ** ((n - 69) / 12)


CHORDS = {'C': [60, 64, 67], 'Am': [57, 60, 64], 'F': [53, 57, 60], 'G': [55, 59, 62], 'Dm': [50, 57, 62], 'E7': [52, 56, 62]}
PENTA = [72, 74, 76, 79, 81, 84]


def bed(t0, t1, bpm=120, prog=('C', 'Am', 'F', 'G'), feel='bounce', gain=1.0, seed=0, melody=True):
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    t = t0; b = 0
    while t < t1 - 0.05:
        ch = CHORDS[prog[(b // 4) % len(prog)]]
        root = ch[0] - 12
        if feel == 'bounce':          # oom-pah: bass on 1 and 3, chord plucks on 2 and 4
            if b % 2 == 0:
                mix_into(music, bass(hz(root if b % 4 == 0 else root + 7), beat * 0.9), t, 0.55 * gain)
            else:
                for n in ch:
                    mix_into(music, pluck(hz(n), beat * 1.2, 0.6, 0.25), t + 0.01 * ch.index(n), 0.16 * gain)
            if melody and rng.random() < 0.55:
                mix_into(music, glock(hz(rng.choice(PENTA))), t + (beat / 2 if rng.random() < 0.3 else 0), 0.09 * gain)
        elif feel == 'gallop':        # quick eighths
            for k in range(2):
                tt = t + k * beat / 2
                if tt >= t1:
                    break
                mix_into(music, bass(hz(root + (0 if k == 0 else 12)), beat * 0.45), tt, 0.5 * gain)
                for n in ch:
                    mix_into(music, pluck(hz(n + 12), beat * 0.5, 0.5, 0.12), tt + 0.005, 0.1 * gain)
            if melody and b % 2 == 0:
                mix_into(music, glock(hz(PENTA[(b // 2) % len(PENTA)])), t, 0.1 * gain)
        elif feel == 'soft':          # sparse warm notes
            if b % 2 == 0:
                for n in ch:
                    mix_into(music, pluck(hz(n), beat * 2.5, 0.35, 0.7), t + 0.04 * ch.index(n), 0.13 * gain)
                mix_into(music, bass(hz(root), beat * 1.8), t, 0.4 * gain)
            if melody and b % 4 == 1:
                mix_into(music, glock(hz(rng.choice(PENTA[:4])), 1.5), t, 0.07 * gain)
        t += beat; b += 1


def theme(t0, gain=1.0):
    """5-note tag: the series' sound (Nib and Toot)"""
    notes = [(0.0, 72), (0.18, 76), (0.36, 79), (0.62, 84), (0.95, 79), (1.2, 84)]
    for dt, n in notes:
        mix_into(music, glock(hz(n), 1.2), t0 + dt, 0.18 * gain)
        mix_into(music, pluck(hz(n - 12), 0.6, 0.5, 0.3), t0 + dt, 0.12 * gain)
    mix_into(music, bass(hz(48), 1.5), t0, 0.5 * gain); mix_into(music, bass(hz(43), 1.0), t0 + 0.95, 0.5 * gain)


# ---------------------------------------------------------------- music plan (stops and returns are the jokes' timing)
theme(0.15)
bed(2.0, 11.8, 120, feel='bounce', seed=1)
bed(12.6, 18.0, 120, ('F', 'C', 'G', 'C'), feel='bounce', gain=0.8, seed=2)
# 18.0-22.3: out (wait for it). 22.9-28.6 small and slow
bed(22.9, 28.6, 92, ('Am', 'F', 'C', 'G'), feel='soft', gain=0.8, seed=3)
# 28.6 stop for the look down; 31.0-35.25 thin two notes
for i, t in enumerate(np.arange(31.0, 35.2, 1.05)):
    mix_into(music, glock(hz(76 if i % 2 == 0 else 74), 1.2), t, 0.08)
bed(35.25, 41.8, 140, ('C', 'F', 'G', 'C'), feel='gallop', seed=4)
bed(41.8, 47.6, 84, ('F', 'C', 'Dm', 'G'), feel='soft', gain=0.9, seed=5)
theme(50.05, 1.0)
# 2 ms fades at every music edge so cuts don't click
for a in (11.8, 18.0, 28.6, 47.6):
    i = int(a * SR); music[i:i + int(0.04 * SR)] *= np.linspace(1, 0, int(0.04 * SR)); music[i + int(0.04 * SR):int((a + 0.6) * SR)] = 0


# ---------------------------------------------------------------- effects
def tone_slide(f0, f1, d):
    t = np.arange(int(d * SR)) / SR
    f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 0.3 * 0.45


def soft_pop(size=1.0, seed=0):
    y = lp(sfx.pop(size, seed), 2600)
    return y / np.max(np.abs(y)) * 0.9


def leak():
    """the breath out of the wrong end: a squeaky balloon-leak 'pweeeet' with flutter"""
    d = 0.8
    t = np.arange(int(d * SR)) / SR
    f = 520 + 140 * np.sin(2 * np.pi * 3 * t) + 120 * t / d
    ph = np.cumsum(f * (1 + 0.04 * np.sin(2 * np.pi * 28 * t))) / SR
    saw = 2 * (ph % 1) - 1
    y = lp(saw, 2200) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.12)
    return y * (0.75 + 0.25 * np.sign(np.sin(2 * np.pi * 24 * t))) * 0.55


def giggle():
    out = np.zeros(int(0.9 * SR))
    for i in range(6):
        sq = sfx.squeak(1100 + 160 * (i % 2) + 40 * i, 0.09, True)
        mix_into(out, sq, i * 0.13, 0.7)
        sq2 = sfx.squeak(700 + 90 * (i % 2), 0.1, True)
        mix_into(out, sq2, i * 0.13 + 0.05, 0.6)
    return out


def scrabble():
    out = np.zeros(int(1.4 * SR))
    for i in range(22):
        mix_into(out, sfx.plink(600 + 300 * (i % 3), 0.06), i * 0.06, 0.5)
    return out


def drumroll(d=1.2):
    rng = np.random.default_rng(7)
    t = np.arange(int(d * SR)) / SR
    y = lp(rng.standard_normal(len(t)), 5000) * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t) ** 2) * np.minimum(1, t / d * 2)
    return y * 0.12


def cricket():
    out = np.zeros(int(0.8 * SR))
    for k in range(2):
        t = np.arange(int(0.12 * SR)) / SR
        y = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 60 * t) > 0) * np.sin(np.pi * t / 0.12)
        mix_into(out, y * 0.12, k * 0.35)
    return out


def clap():
    rng = np.random.default_rng(3)
    t = np.arange(int(0.12 * SR)) / SR
    return lp(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.02) * 0.35


def ding(f=1318.5):
    return sfx.ding(f, 1.2)


def chime_pop(a):
    p = soft_pop(a) * 0.9; d = ding(1568) * 0.6
    n = max(len(p), len(d)); out = np.zeros(n); out[:len(p)] += p; out[:len(d)] += d
    return out


FX = {
    'pop': lambda a: soft_pop(a), 'pop_chime': lambda a: chime_pop(a),
    'boing_small': lambda a: sfx.boing(260, 520, 0.3) * 0.6, 'boing_mid': lambda a: sfx.boing(200, 420, 0.4) * 0.7,
    'boing_big': lambda a: sfx.boing(140, 330, 0.55), 'bomp': lambda a: sfx.bonk(0.3) * 0.8,
    'bomp_big': lambda a: sfx.bonk(0.5) * 1.0, 'creak': lambda a: sfx.toot(95, 0.35, 1.2) * 0.35,
    'cricket': lambda a: cricket(), 'curl': lambda a: tone_slide(500, 1500, 0.18) * 0.5,
    'ding': lambda a: ding(), 'ding_bright': lambda a: ding(1760), 'ding_low': lambda a: ding(880),
    'drum': lambda a: sfx.bonk(0.15) * 0.35, 'tik': lambda a: sfx.plink(1760, 0.1) * 0.7,
    'skip': lambda a: sfx.plink(1318, 0.15) * 0.8, 'drumroll': lambda a: drumroll(1.2),
    'ear_clap': lambda a: clap(), 'fall_whistle': lambda a: tone_slide(1800, 400, 0.5),
    'slide_up': lambda a: tone_slide(400, 1800, 1.4), 'giggle': lambda a: giggle(), 'hup': lambda a: sfx.squeak(900, 0.1),
    'inflate': lambda a: sfx.inflate(0.9 * a + 0.2), 'kick': lambda a: sfx.bonk(0.2) * 0.8, 'leak': lambda a: leak(),
    'nose_squee': lambda a: sfx.squeak(1600, 0.18, True), 'pat': lambda a: sfx.bonk(0.08) * 0.3,
    'phew': lambda a: sfx.whoosh(0.5) * 0.5, 'scrabble': lambda a: scrabble(), 'shup': lambda a: sfx.whoosh(0.18) * 0.6,
    'sigh': lambda a: sfx.whoosh(0.7) * 0.3, 'sniff_big': lambda a: sfx.sniff(0.6), 'sniff_long': lambda a: sfx.sniff(0.8),
    'sniff_short': lambda a: sfx.sniff(0.3), 'squeak_hop': lambda a: sfx.squeak(1200, 0.08),
    'stretch': lambda a: sfx.boing(120, 300, 0.9, vib=8), 'swell': lambda a: np.zeros(1), 'theme': lambda a: np.zeros(1),
    'ting': lambda a: sfx.plink(2637, 0.3), 'tk': lambda a: sfx.plink(2000, 0.05) * 0.6,
    'toot_kind': lambda a: np.concatenate([sfx.toot(392, 0.25, 1.0), sfx.toot(523, 0.35, 1.0)]) * 0.6,
    'toot_puff': lambda a: sfx.toot(330, 0.22, 1.15) * 0.7, 'toot_rise': lambda a: sfx.toot(260 + 200 * a, 0.25, 1.1) * 0.7,
    'toot_scale': lambda a: sfx.toot([262, 330, 392][int(a)], 0.35, 1.0) * (0.7 + 0.15 * a),
    'toot_short': lambda a: sfx.toot(440, 0.18, 1.2) * 0.6, 'whip': lambda a: sfx.whoosh(0.15) * 0.7,
    'whoosh': lambda a: sfx.whoosh(0.4) * 0.7,
    'music_stop': None, 'music_out': None, 'music_back': None,
}

cues = json.load(open(os.path.join(HERE, 'sound_cues.json')))
for t, name, arg in cues:
    f = FX.get(name)
    if f is None:
        continue
    clip = f(arg)
    mix_into(fx, clip, t, 0.9)
# a pop chime layered properly
mixm = music * 0.55 + fx
# gentle pan: music wide, effects centre
L = mixm + 0.02 * np.roll(music, 240); R = mixm + 0.02 * np.roll(music, -240)
st = np.stack([L, R], 1)
st /= max(1e-6, np.max(np.abs(st))) / 0.9
out = os.path.join(sys.argv[1] if len(sys.argv) > 1 else HERE, 'pop_mix_raw.wav')
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print(out)

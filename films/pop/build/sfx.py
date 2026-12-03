"""POP! sound effects, synthesized in code (no licence questions). 48 kHz mono float arrays."""
import numpy as np

SR = 48000


def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.1, sustain=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    e *= np.exp(-t / max(r, 1e-4)) if sustain is None else 1
    return e


def lp(x, cutoff):
    """one-pole low-pass"""
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s; y[i] = s
    return y


def hp(x, cutoff):
    return x - lp(x, cutoff)


def pop(size=1.0, seed=0):
    """Balloon pop: sharp noise crack + low thump + a tiny rubbery flap."""
    rng = np.random.default_rng(seed)
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    crack = rng.standard_normal(n) * np.exp(-t / 0.012)
    crack = hp(crack, 900)
    thump = np.sin(2 * np.pi * (90 / size) * t * (1 - 0.5 * t)) * np.exp(-t / 0.06)
    flap = np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.03) * (rng.standard_normal(n) * 0.3 + 1) * 0.15
    y = 0.9 * crack + 0.7 * thump + flap
    return y / np.max(np.abs(y)) * 0.95


def boing(f0=180, f1=520, d=0.45, vib=14):
    t = t_(d)
    f = f0 + (f1 - f0) * (1 - np.exp(-t / 0.08)) + 30 * np.sin(2 * np.pi * vib * t) * np.exp(-t / 0.25)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * env(len(t), 0.003, d / 3)
    return y * 0.7


def sproing(d=0.35):
    """spikes springing up: fast up-chirp with rattle"""
    t = t_(d)
    f = 300 + 1500 * (t / d) ** 0.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sign(np.sin(ph)) * 0.3 + np.sin(ph) * 0.5
    y *= env(len(t), 0.002, d / 2.5) * (1 + 0.5 * np.sin(2 * np.pi * 35 * t))
    return lp(y, 5000) * 0.6


def squeak(f=1400, d=0.12, up=True):
    t = t_(d)
    ff = f * (1 + (0.5 if up else -0.3) * t / d)
    ph = 2 * np.pi * np.cumsum(ff) / SR
    return np.sin(ph) * np.sin(np.pi * t / d) ** 0.5 * 0.45


def toot(f=260, d=0.6, bend=1.0, seed=1):
    """Baby elephant trunk toot: buzzy saw through a nasal formant, pitch bend."""
    rng = np.random.default_rng(seed)
    t = t_(d)
    ff = f * (1 + (bend - 1) * (t / d)) * (1 + 0.02 * np.sin(2 * np.pi * 6 * t))
    ph = np.cumsum(ff) / SR
    saw = 2 * (ph % 1) - 1
    y = lp(saw, 1800) + 0.04 * rng.standard_normal(len(t))
    y = y + 0.6 * np.sin(2 * np.pi * ph * 2) * 0.3
    e = np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)
    return y * e * 0.5


def inflate(d=1.0, seed=2):
    """Air blowing into a balloon: breathy noise rising in pitch + rubber stretch squeak."""
    rng = np.random.default_rng(seed)
    t = t_(d)
    nz = rng.standard_normal(len(t))
    y = np.zeros_like(nz)
    # sweep a band by mixing two low-passes
    for lo, hi, w in ((300, 900, 0.5), (900, 2500, 0.5)):
        y += w * (lp(nz, hi) - lp(nz, lo))
    y *= (0.3 + 0.7 * t / d)
    s = np.sin(2 * np.pi * np.cumsum(500 + 500 * t / d) / SR) * 0.12 * (t / d)
    e = np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.05)
    return (y * 0.5 + s) * e


def plink(f=880, d=0.25):
    """pizzicato tiptoe step"""
    t = t_(d)
    y = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t / 0.06)
    return y * 0.35


def whoosh(d=0.5, up=True, seed=3):
    rng = np.random.default_rng(seed)
    t = t_(d)
    nz = rng.standard_normal(len(t))
    y = lp(nz, 2500) - lp(nz, 400)
    e = np.sin(np.pi * t / d) ** 2
    return y * e * 0.5


def bonk(d=0.3):
    t = t_(d)
    y = np.sin(2 * np.pi * (220 - 80 * t / d) * t) * np.exp(-t / 0.07) + 0.3 * np.sin(2 * np.pi * 660 * t) * np.exp(-t / 0.03)
    return y * 0.6


def flutter(d=0.6, seed=4):
    """rubber scraps fluttering down"""
    rng = np.random.default_rng(seed)
    t = t_(d)
    y = rng.standard_normal(len(t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * t)))
    return lp(y, 3000) * np.exp(-t / (d / 2)) * 0.15


def sniff(d=0.5, seed=5):
    rng = np.random.default_rng(seed)
    t = t_(d)
    y = lp(rng.standard_normal(len(t)), 3000) - lp(rng.standard_normal(len(t)), 800)
    e = (np.sin(2 * np.pi * 6 * t) > 0) * np.minimum(1, (d - t) / 0.05)
    return y * e * 0.3


def sneeze():
    a = sniff(0.35, 9) * np.linspace(0.5, 1, int(0.35 * SR))
    rng = np.random.default_rng(10)
    t = t_(0.25)
    b = (lp(rng.standard_normal(len(t)), 4000)) * np.exp(-t / 0.06) * 1.2
    return np.concatenate([a, np.zeros(int(0.15 * SR)), b])


def gulp():
    t = t_(0.18)
    return np.sin(2 * np.pi * np.cumsum(500 - 1800 * t) / SR) * np.sin(np.pi * t / 0.18) * 0.4


def ding(f=1318.5, d=1.2):
    t = t_(d)
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2 + 3 * k)) / k for k in (1, 2.76, 5.4))
    return y * 0.3


def mix_into(buf, clip, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    n = min(len(clip), len(buf) - i)
    buf[i:i + n] += clip[:n] * gain

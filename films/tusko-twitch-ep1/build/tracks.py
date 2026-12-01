"""Key tracks from the frame plan: continuous channels (PCHIP through keys, 'lin' and 'step' honoured),
discrete channels (pose, mouth, eye target) with short blends, pop envelopes and cycles."""
import math, re
import numpy as np

N_FRAMES = 6660
CONT = ('p', 'face', 'head', 'bp', 'lids', 'brow', 'ss', 'puff')
DISC = ('pose', 'mouth', 'eye')


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def pchip_slopes(x, y):
    n = len(x)
    h = np.diff(x)
    d = np.diff(y) / h
    m = np.zeros(n)
    if n == 2:
        return np.array([0.0, 0.0])
    for k in range(1, n - 1):
        if d[k - 1] * d[k] <= 0:
            m[k] = 0.0
        else:
            w1 = 2 * h[k] + h[k - 1]
            w2 = h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    return m      # ends 0 = ease in/out at first and last key


class Channel:
    HOLD = {'lids': 6, 'lidsL': 6, 'lidsR': 6, 'brow': 8, 'head': 12, 'ss': 10, 'bp': 12}

    def __init__(self, name, dim=1):
        self.name, self.dim = name, dim
        self.keys = []          # (f, value tuple, interp)
        # Expression-like channels follow the plan's hold rule: a value stays until shortly before the next key,
        # then eases into it over this many frames (instead of drifting across a long gap).
        self.hold = self.HOLD.get(name)

    def add(self, f, v, interp=None):
        v = tuple(float(x) for x in (v if isinstance(v, (list, tuple)) else [v]))
        self.keys = [k for k in self.keys if k[0] != f]
        self.keys.append((f, v, interp))
        self.keys.sort(key=lambda k: k[0])

    def eval_all(self, default, n=N_FRAMES):
        dim = len(default) if isinstance(default, (list, tuple)) else 1
        out = np.zeros((n, dim))
        dflt = np.array(default if isinstance(default, (list, tuple)) else [default], float)
        if not self.keys:
            out[:] = dflt
            return out
        keys = list(self.keys)
        if self.hold:
            ex = []
            for a, b in zip(keys, keys[1:]):
                ex.append(a)
                if b[0] - a[0] > self.hold + 2 and a[2] not in ('lin', 'step'):
                    ex.append((b[0] - self.hold, a[1], None))
            ex.append(keys[-1])
            keys = ex
        self_keys = keys
        fs = np.array([k[0] for k in keys], float)
        vs = np.array([k[1] for k in keys], float)
        if vs.shape[1] != dim:
            vs = np.repeat(vs[:, :1], dim, axis=1)
        frames = np.arange(n)
        for c in range(dim):
            m = pchip_slopes(fs, vs[:, c]) if len(fs) > 1 else np.zeros(1)
            col = np.empty(n)
            col[frames <= fs[0]] = vs[0, c]
            col[frames >= fs[-1]] = vs[-1, c]
            for i in range(len(fs)):
                col[frames == fs[i]] = vs[i, c]
            for i in range(len(fs) - 1):
                a, b = fs[i], fs[i + 1]
                sel = (frames > a) & (frames < b)
                if not sel.any():
                    continue
                t = (frames[sel] - a) / (b - a)
                interp = self_keys[i][2]
                if interp == 'lin':
                    col[sel] = vs[i, c] + (vs[i + 1, c] - vs[i, c]) * t
                elif interp == 'step':
                    col[sel] = vs[i, c]
                else:
                    h = b - a
                    h00 = 2 * t ** 3 - 3 * t ** 2 + 1
                    h10 = t ** 3 - 2 * t ** 2 + t
                    h01 = -2 * t ** 3 + 3 * t ** 2
                    h11 = t ** 3 - t ** 2
                    col[sel] = h00 * vs[i, c] + h10 * h * m[i] + h01 * vs[i + 1, c] + h11 * h * m[i + 1]
            out[:, c] = col
        return out


class Discrete:
    def __init__(self, name):
        self.name = name
        self.keys = []          # (f, value, blend_frames)

    def add(self, f, v, blend=6):
        self.keys = [k for k in self.keys if k[0] != f]
        self.keys.append((f, v, blend))
        self.keys.sort(key=lambda k: k[0])

    def at(self, f):
        """(previous value, current value, blend weight of current 0..1)."""
        prev, cur, w = None, None, 1.0
        for i, (kf, v, bl) in enumerate(self.keys):
            if kf - bl <= f:
                prev, cur = cur, v
                w = 1.0 if f >= kf else smooth((f - (kf - bl)) / max(bl, 1))
            else:
                break
        if prev is None:
            w = 1.0
        return prev, cur, w


def parse_pop(s):
    m = re.match(r'\s*([\d.]+)@(\d+)/(\d+)/(\d+)', str(s))
    if not m:
        return None
    return float(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))


def pop_value(pops, f):
    v = 1.0
    for f0, (s, a, h, o) in pops:
        if f < f0 or f > f0 + a + h + o:
            continue
        t = f - f0
        if t <= a:
            k = 1 - (1 - t / max(a, 1)) ** 2          # ease out to the pop
            x = 1 + (s - 1) * k * (1 + 0.15 * math.sin(math.pi * min(t / max(a, 1), 1)))
        elif t <= a + h:
            x = s + (s - 1) * 0.06 * math.sin((t - a) * 0.9) * math.exp(-(t - a) * 0.25)   # little settle wobble
        else:
            x = s + (1 - s) * smooth((t - a - h) / max(o, 1))
        v = max(v, x) if s >= 1 else min(v, x)
    return v


def parse_cycle(s, f0):
    """'waddle x7 (27 f each) to f429' -> (name, period, start, end)."""
    s = str(s)
    name = re.match(r'\s*([A-Za-z\-]+)', s).group(1).lower()
    per = re.search(r'\((\d+)\s*f', s)
    period = int(per.group(1)) if per else {'waddle': 27, 'paddle': 6, 'skate': 24, 'scamper': 8, 'logrun': 6,
                                            'shiver': 8, 'breath': 60, 'toe-wiggle': 16, 'laugh': 12, 'shove': 10}.get(name, 20)
    end = None
    m = re.search(r'to f(\d+)', s)
    if m:
        end = int(m.group(1))
    m = re.search(r'x([\d.]+)', s)
    if end is None and m:
        end = f0 + int(round(float(m.group(1)) * period))
    return name, period, f0, end

"""Lost Worlds (Glow Films): the film framework (timing, shots, camera, frames). Film 1: Pompeii, the Last Day.
(The same framework as the channel's mythology films, with Lost Worlds timing: a title card and hour cards.)

Timeline
  Narration time n: seconds in audio/lw-bronze.wav (the joined voice parts).
  Film time t: n plus silent gaps the film inserts (the title card, the hour cards, the end card): t = v(n).
  TM.title_start()    film time where the 4 s title card starts (after the cold open, before hour card I)
  TM.card_start(k)    film time where the HOUR card before part k (a chapter's first part, a key of CHAPTERS) starts
  TM.card_end(k)      film time where that hour card ends and the chapter's own pictures begin
  TM.ps(k)            film time where voice part k starts (first word)
  TM.pe(k)            film time where part k's last word ends
  TM.w(k, phrase)     film time of the first word of `phrase` inside part k (k=None: search the whole script)
  TM.we(k, phrase)    film time of the END of the last word of `phrase`
  TM.sent_end(k, n)   film time where the n-th sentence (1-based) of part k ends
  Until the real voice is in, word times are estimated from each part's word count (about 1.95 words/s),
  so every shot must be written with these functions, never with fixed seconds.

Shots
  A shot is Shot(start, draw=..., ...). draw(S) is called once with a ShotCtx and fills a Sketch at shot-local
  times (0 = the shot's first frame) and may set S.cam (tuple or function of u), S.dyn (function u -> items),
  S.night (float or function). A shot runs until the next shot's start. Shots meet on clean cuts.
  Chapter modules (ch_*.py) define  def shots(TM): return [Shot(...), ...]
"""
import json, math, os, re
import numpy as np
import ink2
from ink2 import W, H, Sketch, at_time, render_items, compose

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FPS = 24


def _find(*cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return None


# ------------------------------------------------------------------ easing
def ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k


def env(u, keys):
    """keys: [(t, value)], eased between keys. A key timed before the one ahead of it (word timings can reorder
    keys) is moved to 0.6 s after that one, so the value eases there instead of jumping."""
    if any(b[0] < a[0] for a, b in zip(keys, keys[1:])):
        fixed = [keys[0]]
        for t, v in keys[1:]:
            fixed.append((t if t >= fixed[-1][0] else fixed[-1][0] + 0.6, v))
        keys = fixed
    if u <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if u <= t1:
            return lerp(a, b, ss((u - t0) / max(1e-6, t1 - t0)))
    return keys[-1][1]


def drift(z0, c0, z1, c1, dur):
    """a camera move over the whole shot: from zoom z0 at centre c0 to z1 at c1 (eased, slow start and end)"""
    def cam(u):
        k = ss(u / max(1e-6, dur)) * 0.85 + 0.15 * min(1, max(0, u / max(1e-6, dur)))
        return (z0 + (z1 - z0) * k, c0[0] + (c1[0] - c0[0]) * k, c0[1] + (c1[1] - c0[1]) * k)
    return cam


# ------------------------------------------------------------------ timing
PARTS_DIR = os.path.join(ROOT, 'scripts')
CHAPTERS = {6: "1", 16: "2", 31: "3", 55: "4", 64: "5", 81: "6", 92: "7"}   # first part of each chapter (Bronze Age Collapse: case FILE numbers)
HANDOFF = 104           # first part of the hand-off to film 3 (a YouTube chapter, no card)
CARD_GAP = 4.0          # film seconds of HOUR card inserted before a chapter's first part (script 5d: 4 s)
EXTRA_GAP = {6: 4.0}    # more silent film before a chapter's hour card: the 4 s TITLE card after the cold open
END_CARD = 8.0
LEAD = 1.2              # film seconds before the first word


def _norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))


class Timing:
    def __init__(self):
        self.n = len([f for f in os.listdir(PARTS_DIR) if re.match(r'lw-bronze-p\d+\.txt$', f)])
        self.text = {k: open(os.path.join(PARTS_DIR, f'lw-bronze-p{k}.txt')).read().split()
                     for k in range(1, self.n + 1)}
        self.real = False
        self.k_real = 0                     # parts p1..k_real use the real voice's word timings
        RW = []
        words = _find(os.path.join(HERE, 'narration.words.json'))
        if words:
            RW = json.load(open(words))
            cnt, k = 0, 0
            while k < self.n and cnt + len(self.text[k + 1]) <= len(RW):
                cnt += len(self.text[k + 1]); k += 1
            self.k_real, RW = k, RW[:cnt]
        self.real = self.k_real == self.n
        # the rest is estimated: each part = 0.5 s lead + words / 2.15 + 0.5 s tail (film 2 voice measured 2.1-2.2 words/s), joined with 0.45 s breaths
        self.W = [list(w) for w in RW]
        t = (RW[-1][2] + 0.5 + 0.45) if RW else 0.0
        for k in range(self.k_real + 1, self.n + 1):
            ws = self.text[k]
            t += 0.5
            chars = [len(w) + 2.0 for w in ws]
            per = (len(ws) / 2.15) / sum(chars)
            for w, c in zip(ws, chars):
                d = c * per
                end_pause = 0.35 if w[-1] in '.?!' else (0.12 if w[-1] in ',;:' else 0.0)
                self.W.append([w, round(t, 3), round(t + d * 0.92, 3)])
                t += d + end_pause
            t += 0.5 + 0.45
        # the voice is in but not yet timed word by word (no narration.words.json for these parts): lay each estimated
        # part onto its real place in the join (audio/bronze/offsets.json: [part, start, dur]), so previews and
        # shots follow the real pace until Whisper's word times arrive
        self.from_offsets = False
        offs = _find(os.path.join(ROOT, 'audio', 'bronze', 'offsets.json'))
        if offs and self.k_real < self.n:
            O = {int(p): (float(a), float(d)) for p, a, d in json.load(open(offs))}
            i = sum(len(self.text[k]) for k in range(1, self.k_real + 1))
            for k in range(self.k_real + 1, self.n + 1):
                nw = len(self.text[k])
                if k in O:
                    a0, b0 = self.W[i][1], self.W[i + nw - 1][2]
                    st, du = O[k]
                    a1, b1 = st + 0.12, st + max(0.5, du - 0.55)      # Kokoro: speech starts at once, ~0.55 s of tail
                    f = (b1 - a1) / max(1e-6, b0 - a0)
                    for j in range(i, i + nw):
                        self.W[j][1] = round(a1 + (self.W[j][1] - a0) * f, 3)
                        self.W[j][2] = round(a1 + (self.W[j][2] - a0) * f, 3)
                    self.from_offsets = True
                elif self.from_offsets:       # a part after the voiced ones: keep it after the last real one
                    sh = self.W[i - 1][2] + 0.95 - self.W[i][1]
                    for j in range(i, i + nw):
                        self.W[j][1] += sh
                        self.W[j][2] += sh
                i += nw
        # map each part to its word index range
        self.idx = {}
        i = 0
        for k in range(1, self.n + 1):
            self.idx[k] = (i, i + len(self.text[k]))
            i += len(self.text[k])
        assert i == len(self.W), (i, len(self.W))
        def gap_at(k):
            # the cut for a chapter card goes in the quiet between parts: halfway from the last word to the first,
            # never later than 0.2 s before the first word's timestamp (Whisper often times a plosive's start late,
            # and a cut there would leave the "P" of "Pain" behind the card)
            j = self.idx[k][0]
            first = self.W[j][1]
            if j == 0:
                return first - 0.2
            return min(first - 0.2, (self.W[j - 1][2] + first) / 2)
        self.gaps = [(gap_at(k), CARD_GAP + EXTRA_GAP.get(k, 0.0)) for k in sorted(CHAPTERS)]
        self.narr_end = self.W[-1][2]
        self.DUR = self.v(self.narr_end) + 1.0 + END_CARD

    def v(self, n):
        """narration time -> film time"""
        return n + LEAD + sum(g for (at, g) in self.gaps if n > at)

    def gap_start(self, k):
        """film time where the silence before part k (a chapter's first part) starts: the narration pauses for it"""
        at = dict(zip(sorted(CHAPTERS), [a for a, g in self.gaps]))[k]
        return self.v(at - 1e-6)

    def title_start(self):
        """film time where the title card starts (the gap before chapter I opens with it)"""
        return self.gap_start(min(CHAPTERS))

    def card_start(self, k):
        """film time where the hour card before part k (a chapter's first part) starts"""
        return self.gap_start(k) + EXTRA_GAP.get(k, 0.0)

    def card_end(self, k):
        """film time where that chapter card ends and the chapter's own pictures begin (0.2 s before its first word)"""
        return self.card_start(k) + CARD_GAP

    def ps(self, k):
        return self.v(self.W[self.idx[k][0]][1])

    def pe(self, k):
        return self.v(self.W[self.idx[k][1] - 1][2])

    def _seek(self, k, phrase, after=None):
        seq = [_norm(x) for x in phrase.split()]
        a, b = self.idx[k] if k else (0, len(self.W))
        for i in range(a, b - len(seq) + 1):
            if after is not None and self.v(self.W[i][1]) < after:
                continue
            if [_norm(self.W[i + j][0]) for j in range(len(seq))] == seq:
                return i, i + len(seq) - 1
        raise KeyError(f'phrase not found in p{k}: {phrase}')

    def w(self, k, phrase, after=None):
        return self.v(self.W[self._seek(k, phrase, after)[0]][1])

    def we(self, k, phrase, after=None):
        return self.v(self.W[self._seek(k, phrase, after)[1]][2])

    def sent_end(self, k, n):
        a, b = self.idx[k]
        c = 0
        for i in range(a, b):
            if self.W[i][0][-1] in '.?!' or self.W[i][0].endswith('."') or self.W[i][0].endswith('?"'):
                c += 1
                if c == n:
                    return self.v(self.W[i][2])
        return self.pe(k)

    def words_in(self, t0, t1):
        """script words spoken between film times t0 and t1 (for captions)"""
        return [w for w in self.W if t0 <= self.v(w[1]) < t1]


TM = None


def timing():
    global TM
    if TM is None:
        TM = Timing()
    return TM


# ------------------------------------------------------------------ shots
class ShotCtx:
    def __init__(self, shot, dur):
        self.shot = shot
        self.dur = dur
        self.sk = Sketch(shot.seed, speed=shot.speed)
        self.cam = (1.0, W / 2, H / 2)
        self.dyn = None
        self.night = 0.0

    def t(self, film_time):
        """film time -> this shot's local time"""
        return film_time - self.shot.start


def predrawn(sk, i0, i1=None, lead=0.0):
    """Make sk.items[i0:i1] already fully drawn at the shot's first frame (for a card, map or set the viewer has seen
    before). With lead > 0 they finish inking `lead` seconds into the shot instead, keeping their drawing order."""
    items = sk.items
    i1 = len(items) if i1 is None else i1
    if i1 <= i0:
        return
    if lead <= 0:
        for k in range(i0, i1):
            items[k] = items[k][:-2] + (-1.0, 0.0)
        return
    end = max(it[-2] + it[-1] for it in items[i0:i1])
    beg = min(it[-2] for it in items[i0:i1])
    span = max(1e-6, end - beg)
    for k in range(i0, i1):
        t0, d = items[k][-2], items[k][-1]
        items[k] = items[k][:-2] + ((t0 - beg) * lead / span, d * lead / span)


def soften_fades(items):
    """A wash or ink fill that covers much of the frame and was squeezed into a few frames (timings packed to fit the
    words) reads as a flash. Give big ones at least 0.6 s to fade in, middling ones 0.3 s."""
    out = []
    for it in items:
        if it[0] in ('w', 'k', 'q'):
            P = np.asarray(it[1], float)
            area = float(np.ptp(P[:, 0]) * np.ptp(P[:, 1])) if len(P) > 2 else 0.0
            need = 0.6 if area > 150000 else 0.3 if area > 20000 else 0.0
            if it[-1] < need:
                it = it[:-1] + (need,)
        elif it[0] == 't' and it[-1] > (0.6 if it[1].get('size', 60) < 52 else 0.9):
            # small lettering (references, subtitles, labels) letters itself in 0.6 s at most: a slow wipe of a small
            # line reads as a cut-off word to anyone who looks mid-way
            it = it[:-1] + (0.6 if it[1].get('size', 60) < 52 else 0.9,)
        out.append(it)
    return out


class Shot:
    def __init__(self, start, draw, name='', seed=7, speed=1500.0):
        self.start = float(start)
        self.draw = draw
        self.name = name
        self.seed = seed
        self.speed = speed
        self.end = None
        self._ctx = None

    def build(self):
        if self._ctx is None:
            S = ShotCtx(self, (self.end or self.start + 5) - self.start)
            self.draw(S)
            S.sk.items = soften_fades(S.sk.items)
            self._ctx = S
        return self._ctx

    def items(self, u):
        S = self.build()
        its = at_time(S.sk.items, u)
        if S.dyn is not None:
            its = its + list(S.dyn(u))
        cam = S.cam(u) if callable(S.cam) else S.cam
        night = S.night(u) if callable(S.night) else S.night
        return its, cam, night

    def frame(self, u):
        its, cam, night = self.items(u)
        D, WF, R, LT = render_items(its, cam)
        return compose(D, WF, R, LT, night=night)


FILM = None


def film():
    """all shots of the film in order, each ending where the next starts"""
    global FILM
    if FILM is None:
        import importlib
        T = timing()
        shots = []
        for m in MODULES:
            try:
                mod = importlib.import_module(m)
            except ModuleNotFoundError as e:
                if e.name == m:
                    continue
                raise
            ss_ = mod.shots(T)
            for x in ss_:
                x.module = m
            shots += ss_
        shots.sort(key=lambda s: s.start)
        for a, b in zip(shots, shots[1:]):
            a.end = b.start
        if shots:
            shots[-1].end = T.DUR
        FILM = shots
    return FILM


MODULES = ['ch0', 'ch1', 'ch2', 'ch3', 'ch3b', 'ch4', 'ch5', 'ch6', 'ch7', 'chend']


def shot_at(t):
    F = film()
    k = 0
    for i, s in enumerate(F):
        if s.start <= t + 1e-9:
            k = i
    return F[k]


def frame_at(t):
    s = shot_at(t)
    return s.frame(t - s.start)


# ------------------------------------------------------------------ caption spellings
# Pompeii: scripts/lw-bronze-pN.txt are already the plain caption spellings (the Kokoro markup lives only in
# films/bronze/voice), so nothing is respelt. shown() maps one script word to its caption form.
SHOWN = {}


def shown(w):
    m = re.match(r"^(\W*)(.*?)([.,;:!?]*)$", w)
    a, core, z = m.groups()
    return a + SHOWN.get(core, core) + z

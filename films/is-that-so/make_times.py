"""times.json for Is That So?: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/is-that-so/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
import os
WH = json.load(open(os.environ.get('WHISPER', 'src/narration.whisper.json')))
SCRIPT = open('../../scripts/wisdom-is-that-so.txt').read().split()
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
sm = difflib.SequenceMatcher(None, [norm(w) for w in SCRIPT], [norm(w[0]) for w in WH], autojunk=False)
W = [None] * len(SCRIPT)
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op in ('equal', 'replace') and a1 - a0 == b1 - b0:
        for k in range(a1 - a0):
            W[a0 + k] = [SCRIPT[a0 + k], WH[b0 + k][1], WH[b0 + k][2]]
    elif op in ('replace', 'insert', 'delete') and a1 > a0:
        st = WH[b0][1] if b1 > b0 else (WH[b0 - 1][2] if b0 > 0 else 0.0)
        en = WH[b1 - 1][2] if b1 > b0 else (WH[b0][1] if b0 < len(WH) else st)
        for k in range(a1 - a0):
            W[a0 + k] = [SCRIPT[a0 + k], round(st + (en - st) * k / (a1 - a0), 2), round(st + (en - st) * (k + 1) / (a1 - a0), 2)]
    if op != 'equal':
        print(op, ' '.join(SCRIPT[a0:a1]), '<-', ' '.join(w[0] for w in WH[b0:b1]))
assert all(W), 'unaligned words'
json.dump(W, open('src/narration.words.json', 'w'))
words = [w[0].lower().strip('.,?!"\'') for w in W]


def find(seq, after=0.0):
    seq = seq.lower().split()
    for i in range(len(W) - len(seq) + 1):
        if W[i][1] >= after and words[i:i + len(seq)] == seq:
            return i, i + len(seq) - 1
    raise SystemExit(f'not found: {seq} after {after}')


KEYS = [  # key, phrase, after (shot numbers follow the plan's section 5)
    ('hook', 'a whole village turned', 0), ('turned', 'turned against', 0), ('three', 'only three words', 0),     # 1
    ('longago', 'long ago in japan', 0), ('named', 'zen master named', 0), ('simply', 'he lived simply', 0),                                     # 2
    ('whole', 'the whole village honoured', 0), ('people', 'people said no', 0),                               # 3
    ('near', 'near the temple', 0), ('daughter', 'they had a', 0), ('oneday', 'one day they', 0),              # 4
    ('furious', 'they were furious', 0), ('who', 'who is the father', 0),                                     # 5
    ('fright', 'frightened she told', 0), ('hakuin1', 'hakuin', 'fright'),                                     # 6
    ('born', 'when the baby', 0), ('shouted', 'they shouted every', 0),                                       # 7
    ('yours', 'this child is yours', 0), ('lookafter', 'you look after', 0),                                   # 8
    ('listened', 'the old master listened', 0),                                                              # 9
    ('isthat1', 'is that so', 0), ('took', 'and he took', 0),                                                # 10
    ('after', 'after that his', 0), ('nobody', 'nobody bowed', 0),                                           # 11
    ('learn', 'nobody came to', 0), ('troubled', 'he did not seem troubled', 0),                              # 12
    ('morning', 'every morning he', 0), ('milk', 'asking the neighbours', 0), ('everything', 'and for everything', 0),  # 13
    ('year', 'a year went', 0), ('grew', 'the child grew', 0),                                               # 14
    ('bear', 'and the young mother', 0),                                                                     # 15
    ('truth', 'she told her parents', 0), ('fish', 'the father was', 0),                                     # 16
    ('hurried', 'the three of them', 0), ('bowed', 'her parents bowed', 0),                                  # 17
    ('notyours', 'the child is not', 0), ('may', 'may we take', 0),                                          # 18
    ('fed', 'for a whole year', 0),                                                                          # 19
    ('lifted', 'now hakuin lifted', 0),                                                                      # 20
    ('isthat2', 'is that so', 'lifted'),                                                                     # 21
    ('again', 'the village honoured him again', 0), ('notice', 'he did not seem to notice', 0),               # 22
    ('blame', 'blame came', 0), ('praise', 'praise came', 0),                                                # 23
    ('samewords', 'the same three words carried', 0), ('sameman', 'he was the same man', 0),                  # 24
    ('subscribe', 'for more wisdom', 0),
]
T = {}
for k, ph, after in KEYS:
    a, b = find(ph, T[after] if isinstance(after, str) else after)
    T[k] = W[a][1]
    # the end runs to the end of the clause (the next word carrying , . ? ! ; : or a closing quote), so a hold,
    # a talking mouth or a cut never lands in the middle of a line (round 1 had "They did not arrive | in the same town")
    while b < len(W) - 1 and not re.search(r'[.,?!;:"]$', W[b][0]):
        b += 1
    T[k + '_e'] = W[b][2]
T['_end'] = round(W[-1][2] + 0.3, 2)
# silent holds the picture adds: (narration time, seconds)


def sent_end(t):
    """end of the sentence that the word ending at t belongs to: a hold never lands inside a sentence
    (Gemini, round 2: holds after "Only four words," and "go back out," read as a pause mid-sentence)"""
    b = min(range(len(W)), key=lambda i: abs(W[i][2] - t))
    while b < len(W) - 1 and not re.search(r'[.?!]["\']?$', W[b][0]):
        b += 1
    return W[b][2]


# a hold must start in real silence: Whisper's word ends run early, and a hold at word end + 0.2 s cut the
# tail of "louder" in two (Gemini, Empty Boat round 1: "loud-" gap "-er"). Move each hold to the first 0.15 s
# of quiet in the narration at or after that point.
import wave as _wave, numpy as _np
_w = _wave.open(os.environ.get('NARR_WAV', '../../audio/wisdom-is-that-so.wav')); _sr = _w.getframerate()
_x = _np.frombuffer(_w.readframes(_w.getnframes()), dtype=_np.int16).astype(float)
if _w.getnchannels() > 1:
    _x = _x.reshape(-1, _w.getnchannels()).mean(1)
_hop = int(_sr * 0.01)
_rms = _np.sqrt(_np.convolve(_x ** 2, _np.ones(_hop) / _hop, 'same')[::_hop])
_quiet = _rms < 0.02 * _np.percentile(_rms, 95)


def in_silence(t):
    i = int(t / 0.01)
    while i + 15 < len(_quiet) and not _quiet[i:i + 15].all():
        i += 1
    return round(i * 0.01 + 0.05, 2)


def onset(t0, t1):
    """where the voice really starts in a word Whisper timed from t0: its start can sit in the pause before it
    ("Out" ran 29.44-30.90 with the voice from about 30.6), which made the Shorts' pieces start on silence"""
    a, b = int(t0 / 0.01), int(t1 / 0.01)
    best, i = None, a
    while i < b:                       # the voice starts where the last pause (0.2 s or more) inside [t0, t1] ends
        if _quiet[i]:
            j = i
            while j < b and _quiet[j]:
                j += 1
            if j - i >= 20:
                best = j
            i = j
        else:
            i += 1
    return round((best if best is not None else a) * 0.01, 2)


for k, ph, after in KEYS:
    a, b = find(ph, T[after] if isinstance(after, str) else after)
    T[k + '_on'] = onset(W[a][1], W[a][2])


T['_gaps'] = sorted([[in_silence(sent_end(T[k + '_e']) + 0.2), g] for k, g in (
    ('three', 2.0), ('simply', 0.5), ('people', 0.5), ('oneday', 0.5), ('hakuin1', 1.0), ('lookafter', 0.5),
    ('took', 2.5), ('troubled', 1.0), ('everything', 0.5), ('grew', 0.5), ('bear', 1.0), ('fish', 1.0), ('may', 0.5),
    ('lifted', 1.0), ('isthat2', 3.0), ('notice', 0.5), ('praise', 1.0), ('sameman', 3.0))] +
                      [[max(0.0, round(W[0][1] - 0.15, 2)), 0.6]])     # a breath before the hook, so the opening picture is drawn first
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

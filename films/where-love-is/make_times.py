"""times.json for Where Love Is: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/where-love-is/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
import os
WH = json.load(open(os.environ.get('WHISPER_JSON', 'src/narration.whisper.json')))
SCRIPT = open('../../scripts/wisdom-where-love-is.txt').read().split()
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


KEYS = [  # key, phrase, after
    ('hook', 'an old cobbler waited', 0), ('visitor', 'one great visitor', 0), ('wrong', 'he was watching for', 0),
    ('longago', 'long ago in a', 0), ('martin1', 'named martin', 0), ('room', 'his room was', 0),
    ('through', 'through it he saw', 0), ('passing', 'passing by', 0),
    ('old', 'martin was old', 0), ('wife', 'his wife and', 0), ('gone', 'long gone', 0), ('evenings', 'in the evenings', 0),
    ('lamplight', 'by lamplight', 0),
    ('night', 'one night half', 0), ('voice', 'he heard a voice', 0), ('mvoice', 'martin look into', 0),
    ('look', 'look into the street', 0), ('shall', 'i shall come', 0),
    ('woke', 'he woke before', 0), ('window', 'at the window to', 0),
    ('first', 'first came a', 0), ('soldier', 'an old soldier was', 0), ('tired', 'and he was tired', 0),
    ('tapped', 'martin tapped on', 0), ('comein', 'come in the tea', 0), ('teahot', 'the tea is hot', 0),
    ('next', 'next came thin', 0), ('mother', 'a young mother', 0), ('crying', 'crying with cold', 0),
    ('soup', 'martin gave her', 0), ('wrapped', 'and wrapped his', 0),
    ('shout', 'then a shout', 0), ('boy', 'a boy had', 0), ('sleeve', 'she held him', 0), ('hurried', 'martin hurried out', 0),
    ('letgo', 'let him go grandmother', 0), ('ifhe', 'if he is punished', 0), ('oneapple', 'for one apple', 0),
    ('restofus', 'the rest of us', 0),
    ('sighed', 'she sighed and', 0), ('sorry', 'the boy said sorry', 0), ('lifted', 'when she lifted', 0),
    ('tookit', 'he took it', 0), ('together', 'they walked away', 0),
    ('evening', 'evening came', 0), ('lamps', 'the street lamps', 0), ('noone', 'no one had come', 0),
    ('lit', 'he lit his lamp', 0), ('opened', 'and opened his', 0), ('stirred', 'then something stirred', 0),
    ('stood', 'there stood the', 0), ('itwas1', 'it was i', 'stood'), ('mother2', 'then the mother and', 0),
    ('itwas2', 'it was i', 'mother2'), ('oldwoman2', 'then the old woman', 0), ('apple2', 'the boy with his', 0),
    ('itwas3', 'it was i', 'oldwoman2'),
    ('empty', 'and then the corner', 0), ('page', 'martin looked down', 0), ('stranger', 'i was a stranger', 0),
    ('waited', 'he had waited', 0), ('already', 'he had already', 0), ('three', 'three times', 0),
    ('infront', 'the one in front', 0), ('subscribe', 'for more wisdom', 0),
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
_w = _wave.open(os.environ.get('NARR_WAV', '../../audio/wisdom-where-love-is.wav')); _sr = _w.getframerate()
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
    ('wrong', 2.0), ('passing', 0.5), ('lamplight', 0.5), ('shall', 2.5), ('window', 0.5), ('teahot', 1.0),
    ('wrapped', 1.5), ('restofus', 2.5), ('together', 1.0), ('noone', 2.0), ('stirred', 1.0), ('itwas1', 2.0),
    ('itwas2', 1.0), ('itwas3', 1.5), ('stranger', 2.5), ('three', 2.0), ('infront', 3.0))])
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

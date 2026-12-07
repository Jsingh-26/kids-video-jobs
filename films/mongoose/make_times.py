"""times.json for The Loyal Mongoose: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/mongoose/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
import os
WH = json.load(open(os.environ.get('WHISPER_JSON', 'src/narration.whisper.json')))
SCRIPT = open('../../scripts/wisdom-mongoose.txt').read().split()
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
    ('hook', 'a mother came home', 0), ('stain', 'a dark stain', 0), ('alone', 'her baby was alone', 0),
    ('longago', 'long ago in a', 0), ('babyson', 'a baby son', 0), ('veryday', 'on the very day', 0),
    ('pup', 'a mongoose pup', 0), ('tookit', 'and she took it', 0), ('raised', 'she raised the two', 0),
    ('sidebyside', 'side by side', 0),
    ('slept', 'the mongoose slept by', 0), ('followed', 'and followed the boy', 0), ('wild', 'but it was a', 0),
    ('teeth', 'with sharp teeth', 0), ('trusted', 'the mother never quite', 0),
    ('morning', 'one morning she had', 0), ('husband', 'her husband was out', 0), ('asleep', 'the baby was asleep', 0),
    ('lay', 'and the mongoose lay', 0), ('stood', 'she stood at the', 0), ('moment', 'a long moment', 0),
    ('went', 'then she went', 0),
    ('gone', 'while she was gone', 0), ('cobra', 'a black cobra', 0), ('toward', 'and moved toward the', 0),
    ('rose', 'the mongoose rose', 0), ('small', 'it was small', 0), ('snakenot', 'the snake was not', 0),
    ('fought', 'it fought anyway', 0), ('still1', 'until the snake lay', 0),
    ('slept2', 'the baby slept through', 0), ('proud', 'and the mongoose proud', 0), ('meet', 'to meet her', 0),
    ('path', 'she came up the', 0), ('running', 'she saw it running', 0), ('mouth', 'she saw its mouth', 0),
    ('stained', 'stained dark', 'mouth'), ('feared', 'and everything she had', 0),
    ('callout', 'she did not call', 0), ('look', 'she did not go', 0), ('threw', 'she threw the heavy', 0),
    ('broke', 'the pot broke', 0), ('still2', 'the mongoose lay still', 0),
    ('raninside', 'she ran inside', 0), ('cradle', 'the baby was asleep in', 'raninside'), ('unharmed', 'unharmed', 0),
    ('floor', 'and on the floor', 0), ('understood', 'then she understood', 0),
    ('backout', 'she went back out', 0), ('knelt', 'and knelt in', 0), ('lifted', 'she lifted the little', 0),
    ('held', 'and held it', 0), ('wept', 'she wept', 0), ('changed', 'it changed nothing', 0),
    ('onemoment', 'it would have taken', 0), ('carried', 'she carried that moment', 0), ('subscribe', 'for more wisdom', 0),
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
_w = _wave.open(os.environ.get('NARR_WAV', '../../audio/wisdom-mongoose.wav')); _sr = _w.getframerate()
_x = _np.frombuffer(_w.readframes(_w.getnframes()), dtype=_np.int16).astype(float)
if _w.getnchannels() > 1:
    _x = _x.reshape(-1, _w.getnchannels()).mean(1)
_hop = int(_sr * 0.01)
_rms = _np.sqrt(_np.convolve(_x ** 2, _np.ones(_hop) / _hop, 'same')[::_hop])
_quiet = _rms < 0.05 * _np.percentile(_rms, 95)      # 5 percent: some takes carry a little breath noise in their pauses (Banyan Deer)


def in_silence(t):
    i = int(t / 0.01)
    # 0.25 s of quiet: a 0.18 s dip between "look" and its k-release would have put the hold before the click (Mongoose)
    while i + 25 < len(_quiet) and not _quiet[i:i + 25].all():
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


def sent_last_start(t):
    """where to start looking for the hold's quiet: just inside the last word of the sentence the word ending at t
    belongs to (Whisper can stretch a last word's end over the pause and into the next line; Banyan Deer)"""
    b = min(range(len(W)), key=lambda i: abs(W[i][2] - t))
    while b < len(W) - 1 and not re.search(r'[.?!]["\']?$', W[b][0]):
        b += 1
    return max(W[b][1] + 0.12, W[b][2] - 0.25)


# silent holds (story plan section 5 notes): only at sentence ends, each placed in the first measured silence
T['_gaps'] = sorted([[in_silence(sent_last_start(T[k + '_e'])), g] for k, g in (
    ('alone', 2.0), ('sidebyside', 0.5), ('trusted', 0.5), ('went', 1.0), ('snakenot', 0.5), ('still1', 2.0),
    ('slept2', 1.0), ('meet', 0.5), ('feared', 0.5), ('look', 1.5), ('still2', 2.0), ('understood', 2.0), ('held', 0.5),
    ('changed', 2.0), ('carried', 3.0))])
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

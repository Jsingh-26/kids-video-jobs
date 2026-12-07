"""times.json for The Old Man Who Moved Mountains: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/moving-mountains/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
import os
WH = json.load(open(os.environ.get('WHISPER', 'src/narration.whisper.json')))
SCRIPT = open('../../scripts/wisdom-moving-mountains.txt').read().split()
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
    ('hook', 'a man of ninety', 0), ('basket1', 'picked up a basket', 0), ('carry', 'and began to carry', 0),         # 1
    ('longago', 'long ago in china', 0), ('mountains', 'two great mountains', 0),                                   # 2
    ('togo', 'to go anywhere', 0), ('around', 'the long way around', 0),                                            # 3
    ('story', 'the story gives him', 0), ('foolish', 'the foolish old man', 'story'),                               # 4
    ('morning', 'one morning he called', 0), ('dig', 'let us dig', 0), ('road', 'and make a straight road', 0),      # 5
    ('level', 'you could not level', 0), ('where', 'and where would you', 0), ('sea', 'in the sea', 0),
    ('others', 'said the others', 0),                                                                               # 6
    ('began', 'so they began', 0),                                                                                  # 8
    ('broke', 'the old man his son', 0), ('baskets', 'away in baskets', 0), ('neighbour', "a neighbour's little", 0),
    ('teeth', 'still losing his', 0), ('running', 'came running to help', 0),                                       # 9
    ('seafar', 'the sea was far', 0), ('journey', 'one journey there', 0), ('summer', 'winter to summer', 0),        # 10
    ('river', 'at the river bend', 0), ('calls', 'a man the story calls', 0), ('came', 'he came and he', 0),
    ('laughed', 'and he laughed', 0),                                                                               # 11
    ('howfoolish', 'how foolish you are', 0), ('years', 'with the years you', 0), ('grass', 'clear the grass', 0),   # 12
    ('putdown', 'the old man put down', 0),                                                                         # 13
    ('gone', 'when i am gone', 0), ('mychildren', 'there will be my children', 0), ('theyhave', 'they will have children', 0),
    ('theirs', 'and theirs will have', 0), ('onandon', 'we will go on and on', 0),                                  # 14
    ('notgrow', 'but the mountain will not grow', 0), ('why', 'why should it not', 0),                             # 15
    ('noanswer', 'the wise old man had no answer', 0),                                                              # 16
    ('someone', 'but someone else was', 0), ('spirit', 'the spirit of the mountain', 0), ('afraid', 'and was afraid', 0),
    ('never', 'this man was never', 0),                                                                             # 17
    ('hurried', 'it hurried to the', 0), ('heaven', 'heaven was moved', 0), ('giants', 'and sent two giants', 0),
    ('lifted', 'they lifted the mountains', 0), ('carried', 'and carried them away', 0),                           # 18
    ('nextmorning', 'next morning the old', 0), ('opened', 'opened his door', 0), ('road2', 'there was the road', 0),  # 20
    ('right', 'the wise man was right', 0), ('cannot', 'one old man cannot', 0),                                    # 21
    ('neverfeared', 'the mountain never feared', 0), ('feared2', 'it feared that he', 0), ('begun', 'that he had begun', 0),
    ('notstop', 'and would not stop', 0),                                                                           # 22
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
_w = _wave.open(os.environ.get('NARR_WAV', '../../audio/wisdom-moving-mountains.wav')); _sr = _w.getframerate()
_x = _np.frombuffer(_w.readframes(_w.getnframes()), dtype=_np.int16).astype(float)
if _w.getnchannels() > 1:
    _x = _x.reshape(-1, _w.getnchannels()).mean(1)
_hop = int(_sr * 0.01)
_rms = _np.sqrt(_np.convolve(_x ** 2, _np.ones(_hop) / _hop, 'same')[::_hop])
_quiet = _rms < 0.05 * _np.percentile(_rms, 95)      # 5 percent: some takes carry a little breath noise in their pauses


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


def sent_last_start(t):
    """start time of the last word of the sentence that the word ending at t belongs to"""
    b = min(range(len(W)), key=lambda i: abs(W[i][2] - t))
    while b < len(W) - 1 and not re.search(r'[.?!]["\']?$', W[b][0]):
        b += 1
    return max(W[b][1] + 0.12, W[b][2] - 0.25)


# the hold starts in the first real quiet after the sentence's last word begins (Whisper can stretch a last word's end
# over the pause and into the next line; The Banyan Deer: "here?" ran 127.6-129.2 while the next line began at 129.3)
T['_gaps'] = sorted([[in_silence(sent_last_start(T[k + '_e'])), g] for k, g in (
    ('carry', 2.0), ('around', 0.5), ('foolish', 0.5), ('others', 1.5), ('began', 2.0), ('running', 0.5), ('summer', 1.0),
    ('laughed', 0.5), ('putdown', 1.0), ('notgrow', 2.5), ('noanswer', 1.5), ('never', 0.5), ('carried', 2.5),
    ('road2', 1.0), ('cannot', 0.5), ('notstop', 3.5))] +
                      [[max(0.0, round(W[0][1] - 0.15, 2)), 0.6]])     # a breath before the hook, so the opening picture is drawn first
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

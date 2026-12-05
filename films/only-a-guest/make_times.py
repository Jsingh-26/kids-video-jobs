"""times.json for Only a Guest: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/only-a-guest/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
WH = json.load(open('src/narration.whisper.json'))
SCRIPT = open('../../scripts/wisdom-only-a-guest.txt').read().split()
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
    ('hook', 'a ragged stranger', 0), ('inn1', 'an inn and', 0), ('prove', 'could not prove', 0),
    ('longago', 'long ago there', 0), ('golden', 'he had a golden', 0), ('guards', 'and a hundred', 0),
    ('still', 'and still he', 0), ('rest', 'he could not rest', 0),
    ('night', 'one night he', 0), ('steps', 'slow heavy steps', 0), ('back', 'back and forth', 0), ('who', 'who is there', 0),
    ('friend', 'a friend said', 0), ('camel', 'i have lost', 0), ('looking', 'i am looking', 0),
    ('acamel', 'a camel on', 0), ('roof2', 'on a palace roof said', 0), ('fool', 'you fool', 0),
    ('stranger', 'is it any', 0), ('god', 'than looking for', 0), ('goldbed', 'on a golden bed', 0),
    ('away', 'the footsteps went', 0), ('awake', 'the king lay', 0),
    ('nextday', 'the next day', 0), ('traveller', 'a ragged traveller', 0),
    ('want', 'what do you want', 0), ('bed', 'a bed for', 0), ('ininn', 'in this inn', 0),
    ('notinn', 'this is not', 0), ('palace', 'this is my palace', 0),
    ('before', 'who lived here', 0), ('father', 'my father', 0), ('before2', 'and before him', 0),
    ('hisfather', 'his father', 0), ('where', 'and where are', 0),
    ('gone', 'gone said the', 0),
    ('people', 'people come stay', 0), ('what', 'what do you call', 0),
    ('turned', 'he turned and', 0), ('verystill', 'the king sat', 0),
    ('soon', 'soon after ibrahim', 0), ('crown', 'left his crown', 0), ('walked', 'and walked out of', 0),
    ('most', 'most tellings end', 0), ('life', 'his life did', 0),
    ('years', 'years later a', 0), ('owner', 'one day the', 0), ('bring', 'bring me a', 0),
    ('brought', 'the keeper brought', 0), ('sour', 'it was sour', 0), ('another', 'he brought another', 0),
    ('sour2', 'sour again', 0),
    ('allyears', 'all these years', 0), ('sweet', 'and you cannot', 0),
    ('hired', 'you hired me', 0), ('taste', 'not to taste', 0),
    ('stared', 'the owner stared', 0), ('wasking', 'he did not know', 0),
    ('easy', 'it is easy', 0), ('guest', 'it is harder', 0),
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
_w = _wave.open('../../audio/wisdom-only-a-guest.wav'); _sr = _w.getframerate()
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


T['_gaps'] = sorted([[in_silence(sent_end(T[k + '_e']) + 0.2), g] for k, g in (
    ('prove', 2.0), ('rest', 0.5), ('fool', 0.5), ('god', 2.5), ('awake', 1.5), ('ininn', 0.5), ('where', 2.0),
    ('gone', 1.5), ('what', 1.0), ('verystill', 2.0), ('walked', 1.5), ('life', 1.0), ('sour2', 0.5), ('taste', 3.0),
    ('wasking', 1.5), ('guest', 3.0))])
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

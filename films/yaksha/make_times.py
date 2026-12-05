"""times.json for Which Brother Would You Save?: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/yaksha/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
WH = json.load(open('src/narration.whisper.json'))
SCRIPT = open('../../scripts/wisdom-yaksha.txt').read().split()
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
    ('hook', 'four brothers lay', 0), ('fifth', 'and a voice told', 0), ('choose', 'choose one to live', 0),
    ('longago', 'long ago five', 0), ('kingdom', 'lost their kingdom', 0), ('exile', 'and lived in exile', 0),
    ('burning', 'one burning day', 0), ('ahead', 'one of them went', 0),
    ('nakula', 'found a clear lake', 0), ('bent', 'as he bent', 0), ('voice', 'a voice spoke', 0),
    ('mine', 'this lake is mine', 0), ('answer', 'answer my questions', 0),
    ('lookedup', 'he looked up', 0), ('crane', 'saw only a', 0), ('drank', 'he drank and', 0), ('fell', 'fell still on', 0),
    ('onebyone', 'one by one', 0), ('eachsaw', 'each saw the', 0), ('eachheard', 'each heard the', 0),
    ('eachdrank', 'each drank anyway', 0),
    ('last', 'last came the', 0), ('throat', 'his throat burned', 0), ('notdrink', 'but he did not', 0),
    ('ask', 'ask he said', 0),
    ('wind', 'what is faster', 0), ('mind', 'the mind', 0), ('grass', 'what is more', 0), ('worries', 'our worries', 0),
    ('earth', 'what is heavier', 0), ('mother', 'a mother', 0), ('wonder', 'and what is the greatest', 0),
    ('everyday', 'every day people', 0), ('rest', 'and the rest of us', 0), ('asif', 'as if we never', 0),
    ('thatis', 'that is the greatest', 0), ('silent', 'the crane was silent', 0),
    ('answered', 'you have answered', 0), ('chooseone', 'choose one brother', 0),
    ('lookedat', 'he looked at them', 0), ('bhima', 'bhima strong as', 0), ('arjuna', 'arjuna the finest', 0),
    ('needed', 'he needed them', 0),
    ('letnak', 'let nakula live', 0), ('nakq', 'nakula not the', 0), ('strong', 'not the strong', 0),
    ('archer', 'not the archer', 0),
    ('queens', 'my father had', 0), ('stillhas', 'my mother still', 0), ('other', 'nakula is the other', 0),
    ('each', 'let each of', 0),
    ('could', 'you could have', 0), ('fair', 'you chose what', 0), ('allfour', 'so all four', 0),
    ('woke', 'the brothers woke', 0),
    ('where', 'where the crane', 0), ('dharma', 'it was dharma', 0),
    ('riddles', 'the riddles tested', 0), ('lastq', 'the last question', 0),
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
_w = _wave.open('../../audio/wisdom-yaksha.wav'); _sr = _w.getframerate()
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


HOLDS = (('choose', 2.0), ('ahead', 0.5), ('fell', 1.0), ('eachdrank', 1.0), ('notdrink', 1.0), ('ask', 0.5),
         ('mother', 0.5), ('thatis', 2.5), ('silent', 2.0), ('needed', 1.0), ('letnak', 2.5), ('each', 1.5),
         ('allfour', 2.0), ('woke', 1.0), ('dharma', 1.5), ('lastq', 3.0))
T['_gaps'] = sorted([[in_silence(sent_end(T[k + '_e']) + 0.2), g] for k, g in HOLDS])
# measured voice onsets (Short pieces start here, not on Whisper's word start, which folds the pause in)


def onset(t):
    i = int(t / 0.01)
    while i > 0 and not _quiet[i - 1:i + 1].all():
        i -= 1
    while i < len(_quiet) - 1 and _quiet[i]:
        i += 1
    return round(i * 0.01, 2)


for k, _p, _a in KEYS:
    T[k + '_on'] = onset(T[k] - 0.05)
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

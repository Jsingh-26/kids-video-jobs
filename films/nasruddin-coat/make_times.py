"""times.json for Eat, My Coat!: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/nasruddin-coat/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
import os
WH = json.load(open(os.environ.get('WHISPER_JSON', 'src/narration.whisper.json')))
SCRIPT = open('../../scripts/wisdom-nasruddin-coat.txt').read().split()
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
    ('hook', 'a man once fed', 0), ('fed', 'fed his dinner', 0), ('tocoat', 'to his coat', 0), ('reason', 'he had a very', 0),
    ('longago', 'long ago in a', 0), ('named', 'a man named nasruddin', 0), ('evening', 'one evening a rich', 0),
    ('came', 'nasruddin came straight', 0), ('dusty', 'in his dusty work', 0),
    ('nobody', 'nobody greeted him', 0), ('servant1', 'a servant looked at', 0), ('sleeves', 'at his sleeves', 0),
    ('led', 'and led him to', 0),
    ('waited', 'he waited', 0), ('bowl', 'a bowl of soup came', 0), ('stopped', 'and stopped two seats', 0),
    ('dishes', 'the dishes went past', 0), ('talk', 'the talk went past', 0), ('never', 'the host never once', 0),
    ('sohe', 'so he got up', 0), ('wenthome', 'and went home', 0),
    ('athome', 'at home nasruddin washed', 0), ('puton', 'he put on his finest', 0), ('longone', 'the long one', 0),
    ('trimmed', 'trimmed with fur', 0),
    ('walked', 'then he walked back', 0), ('thistime', 'this time the servant', 0), ('endof', 'from the end of', 0),
    ('welcome', 'nasruddin welcome welcome', 0), ('bowed', 'the servant bowed', 0), ('stood', 'the host stood up', 0),
    ('tookarm', 'took him by the', 0), ('seated', 'and seated him at', 0),
    ('best', 'the best soup in', 0), ('everyone', 'everyone waited for him', 0),
    ('lifted', 'nasruddin lifted his sleeve', 0), ('dipped', 'and dipped it into', 0), ('eat1', 'eat my coat', 0),
    ('eat2', 'eat', 'eat1_e'),
    ('silent', 'the table went silent', 0), ('stared', 'the host stared', 0), ('what', 'nasruddin what are you', 0),
    ('feeding', 'i am feeding your', 0), ('anhour', 'an hour ago i', 0), ('noseat', 'and there was no seat', 0),
    ('nosoup', 'and no soup', 0), ('both', 'now i have both', 0), ('mustbe', 'so it must be', 0),
    ('invited', 'coat you invited', 0),
    ('spoke', 'nobody spoke', 0), ('dripping', 'the host looked at the', 0), ('ownrobe', 'he looked at his own', 0),
    ('laugh', 'then he began to', 0), ('red', 'red to the ears', 0),
    ('second', 'he called for a', 0), ('thisone', 'and this one', 0), ('fornas', 'is for nasruddin', 0),
    ('same', 'it was the same', 0), ('onlycoat', 'only the coat was', 0),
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
_w = _wave.open(os.environ.get('NARR_WAV', '../../audio/wisdom-nasruddin-coat.wav')); _sr = _w.getframerate()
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
# over the pause and into the next line: "here?" ran 127.6-129.2 while the next line began at 129.3)
T['_gaps'] = sorted([[in_silence(sent_last_start(T[k + '_e'])), g] for k, g in (
    ('reason', 2.0), ('dusty', 0.5), ('stopped', 1.0), ('never', 0.5), ('wenthome', 1.0), ('endof', 0.5), ('seated', 0.5),
    ('everyone', 1.5), ('eat2', 2.5), ('noseat', 0.5), ('invited', 2.5), ('ownrobe', 1.0), ('fornas', 1.0),
    ('onlycoat', 2.0), ('subscribe', 1.0))])
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

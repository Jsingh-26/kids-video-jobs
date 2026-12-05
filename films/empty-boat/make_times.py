"""times.json for The Empty Boat: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/empty-boat/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
WH = json.load(open('src/narration.whisper.json'))
SCRIPT = open('../../scripts/wisdom-empty-boat.txt').read().split()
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
    ('hook', 'an old boatman was', 0), ('saw', 'then he saw who', 0),
    ('longago', 'long ago in china', 0), ('jar', 'one jar paid', 0),
    ('morning', 'one morning mist', 0), ('rowed', 'he rowed slowly', 0), ('listened', 'and listened', 0),
    ('outof', 'out of the mist', 0), ('struck', 'it struck his', 0), ('jars', 'the jars knocked', 0),
    ('tipped', 'one tipped over', 0),
    ('jumped', 'the old man jumped', 0), ('fool', 'fool are you', 0),
    ('noone', 'no one answered', 0), ('again', 'he shouted again', 0),
    ('thinned', 'then the mist thinned', 0), ('turned', 'the other boat turned', 0), ('nooars', 'no oars', 0),
    ('norower', 'no rower', 0), ('rope', 'only a broken rope', 0),
    ('empty', 'the boat was empty', 0),
    ('mouth', 'his mouth was', 0), ('anger', 'his anger had', 0), ('laughed', 'and then alone', 0),
    ('tied', 'he tied the', 0),
    ('most', 'most tellings end', 0), ('hisday', 'his day did', 0),
    ('evening', 'that evening rowing', 0), ('knock', 'he felt the same', 0), ('rang', 'the jars rang', 0),
    ('boy', 'this time a boy', 0), ('sunset', 'he had been watching', 0),
    ('rose', 'the shout rose', 0), ('same', 'the very same', 0),
    ('stopped', 'then he stopped', 0), ('river', 'the same river', 0), ('sameknock', 'the same knock', 0),
    ('blame', 'the only new', 0),
    ('still', 'the boy sat', 0), ('morning2', 'this morning said', 0), ('laughed2', 'and i laughed', 0),
    ('aim', 'you did not aim', 0),
    ('steadied', 'he steadied the', 0), ('current', 'mind the current', 0), ('pulls', 'it pulls left', 0),
    ('home', 'they rowed home', 0), ('strikes', 'most of what', 0),
    ('teacher', 'a teacher in', 0), ('ifyou', 'if you could', 0), ('harm', 'who could harm', 0),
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
_w = _wave.open('../../audio/wisdom-empty-boat.wav'); _sr = _w.getframerate()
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
    ('saw', 2.0), ('listened', 1.0), ('again', 1.0), ('rope', 1.0), ('empty', 3.0), ('laughed', 1.0), ('tied', 0.5),
    ('hisday', 1.0), ('blame', 1.0), ('aim', 2.5), ('home', 1.0), ('strikes', 1.5), ('harm', 3.0))])
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

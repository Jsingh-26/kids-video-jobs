"""times.json for Karna's Gold: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/karna-gold/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps
import os
WH = json.load(open(os.environ.get('WHISPER_JSON', 'src/narration.whisper.json')))
SCRIPT = open('../../scripts/wisdom-karna-gold.txt').read().split()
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
words = [w[0].lower().strip('.,?!"\':;') for w in W]


def find(seq, after=0.0):
    seq = seq.lower().split()
    for i in range(len(W) - len(seq) + 1):
        if W[i][1] >= after and words[i:i + len(seq)] == seq:
            return i, i + len(seq) - 1
    raise SystemExit(f'not found: {seq} after {after}')


KEYS = [  # key, phrase, after
    ('hook', 'krishna raised two', 0), ('saidto', 'said to arjuna', 0), ('bysunset', 'away by sunset', 0),
    ('began', 'it began with', 0), ('archer', 'arjuna the great', 0), ('kepthearing', 'kept hearing one', 0),
    ('karnaman', 'that man was karna', 0), ('igive', 'i give too', 0), ('whyhim', 'why him', 0),
    ('notanswer', 'krishna did not answer', 0), ('pointed', 'he pointed at', 0), ('turned', 'and they turned', 0),
    ('givethese', 'give these to', 0), ('village', 'that village', 0), ('allofit', 'all of it', 0),
    ('beforesun', 'before the sun sets', 0),
    ('called', 'arjuna called the', 0), ('fair', 'he meant to be', 0),
    ('dug', 'he dug out', 0), ('weighed1', 'and weighed it', 0),
    ('widow', 'for a widow', 0), ('family', 'for a large', 0), ('lazy', 'for a lazy', 0),
    ('line', 'the line grew', 0), ('dug2', 'he dug and', 0), ('weighed2', 'and weighed and', 'dug2'),
    ('judged', 'and judged', 'dug2'),
    ('noon', 'noon passed', 0), ('blistered', 'his hands blistered', 0), ('however', 'and however much', 0),
    ('touched', 'the sun touched', 0), ('putdown', 'arjuna put down', 0), ('cannot', 'i cannot finish', 0),
    ('rest', 'then rest said', 0), ('sentfor', 'and he sent for', 0),
    ('came', 'karna came and', 0), ('bowed1', 'and bowed', 'came'), ('these2', 'these two mountains said', 0),
    ('gone', 'before the sun is gone', 0),
    ('looked', 'karna looked at', 0), ('farmers', 'two farmers were', 0), ('calledto', 'he called to them', 0),
    ('those', 'those two mountains he', 0), ('yours', 'they are yours', 0), ('share', 'share them as', 0),
    ('still', 'the farmers stood', 0),
    ('bowed2', 'karna bowed to krishna', 0), ('walked', 'and walked away', 'bowed2'), ('lookback', 'he did not look', 0),
    ('stared', 'arjuna stared after', 0), ('notime', 'it took him', 0),
    ('gavewell', 'you gave well', 0), ('deciding', 'but all day', 0), ('deserved', 'who deserved your', 0),
    ('holding', 'you never stopped', 0),
    ('andkarna', 'and karna', 'holding'), ('firsttwo', 'karna gave it to', 0), ('never', 'he never thought', 0),
    ('nothing', 'so there was nothing', 0),
    ('hands', 'arjuna looked at his', 0), ('askagain', 'he did not ask', 0),
    ('oneman', 'one man spent', 0), ('other', 'the other never', 0),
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
_w = _wave.open(os.environ.get('NARR_WAV', '../../audio/wisdom-karna-gold.wav')); _sr = _w.getframerate()
_x = _np.frombuffer(_w.readframes(_w.getnframes()), dtype=_np.int16).astype(float)
if _w.getnchannels() > 1:
    _x = _x.reshape(-1, _w.getnchannels()).mean(1)
_hop = int(_sr * 0.01)
_rms = _np.sqrt(_np.convolve(_x ** 2, _np.ones(_hop) / _hop, 'same')[::_hop])
_quiet = _rms < 0.05 * _np.percentile(_rms, 95)      # 5 percent: some takes carry a little breath noise in their pauses


def in_silence(t):
    i = int(t / 0.01)
    while True:
        while i + 15 < len(_quiet) and not _quiet[i:i + 15].all():
            i += 1
        # a final plosive ("like.", "back.") has a silent closure, then its release 0.1-0.3 s later: a hold put in the
        # closure leaves the release alone after the hold, heard as a click (Gemini, Karna's Gold round 1). If a short
        # burst (<= 0.15 s) follows within 0.35 s, the hold starts after it.
        j = i + 15
        while j < min(len(_quiet), i + 35) and _quiet[j]:
            j += 1
        if j >= min(len(_quiet), i + 35):
            break
        k = j
        while k < len(_quiet) and not _quiet[k]:
            k += 1
        if k - j > 15:
            break
        i = k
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
    ('bysunset', 2.0), ('karnaman', 0.5), ('whyhim', 0.5), ('turned', 1.0), ('beforesun', 0.5), ('however', 1.0),
    ('cannot', 2.0), ('sentfor', 0.5), ('share', 2.5), ('still', 1.0), ('lookback', 1.0), ('holding', 1.0),
    ('nothing', 2.0), ('askagain', 1.0), ('other', 3.0))])
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

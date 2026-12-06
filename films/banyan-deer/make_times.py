"""times.json for The Banyan Deer: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/banyan-deer/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
import os
WH = json.load(open(os.environ.get('WHISPER_JSON', 'src/narration.whisper.json')))
SCRIPT = open('../../scripts/wisdom-banyan-deer.txt').read().split()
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
    ('hook', 'a golden deer laid', 0), ('golden', 'golden deer laid', 0), ('notturn', 'it was not his turn', 0),
    ('longago', 'long ago a king', 0), ('hunt', 'loved to hunt', 0),
    ('people', 'so his people drove', 0), ('shut', 'and shut the gate', 0),
    ('each', 'each herd had', 0), ('goldnose', 'golden from nose', 0), ('called', 'one was called', 0),
    ('banyan1', 'the banyan deer', 'called'), ('branch1', 'the other the branch', 0),
    ('thesetwo', 'these two said', 0), ('harmed', 'are never to be', 0),
    ('arrows', 'but every day the', 0), ('taken', 'for each deer taken', 0),
    ('bargain', 'so the two deer', 0), ('hard', 'a hard bargain', 0), ('lot1', 'chosen by lot', 0),
    ('walk1', 'would walk to the', 0),
    ('grim', 'it was grim', 0), ('fair', 'but it was fair', 0),
    ('fell', 'then the lot fell', 0), ('carrying', 'carrying a fawn', 0),
    ('went', 'she went to her', 0), ('letmy', 'let my turn pass', 0),
    ('lotis', 'the lot is the', 0), ('cannot', 'i cannot send another', 0),
    ('sowent', 'so she went to', 0), ('quiet', 'he was quiet for', 0), ('gohome', 'go home he said', 0),
    ('passed', 'your turn has passed', 0),
    ('didnot', 'he did not send', 0), ('morning', 'in the morning the', 0), ('himself', 'the golden deer himself', 0),
    ('ran', 'the cook ran for', 0),
    ('kingof', 'king of the deer', 0), ('gave', 'i gave you your', 0), ('why', 'why are you here', 0),
    ('mother', "a mother's turn came", 0), ('couldnot', 'i could not send', 0), ('came', 'so i came myself', 0),
    ('speak', 'the king could not speak', 0), ('rise', 'rise he said', 0), ('spare', 'i spare you and', 0),
    ('andher', 'and her', 'spare'),
    ('didrise', 'the deer did not rise', 0), ('myherd', 'and my herd', 0), ('sparethem', 'i spare them', 0),
    ('branchherd', 'and the branch herd', 0), ('themtoo', 'them too', 0),
    ('beyond', 'and the deer beyond', 0), ('birds', 'the birds', 'beyond'), ('fish', 'the fish', 'beyond'),
    ('allof1', 'all of them said', 0), ('allof2', 'all of them', 'allof1_e'), ('onlythen', 'only then did', 0),
    ('spring', "the doe's fawn was", 0), ('safe', 'the banyan deer had been', 0), ('count', 'he did not count', 0),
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
_w = _wave.open(os.environ.get('NARR_WAV', '../../audio/wisdom-banyan-deer.wav')); _sr = _w.getframerate()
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
    ('notturn', 2.0), ('shut', 0.5), ('harmed', 0.5), ('taken', 1.0), ('fair', 1.0), ('walk1', 1.0), ('carrying', 1.0), ('cannot', 0.5),
    ('passed', 2.5), ('didnot', 2.0), ('himself', 1.0), ('why', 0.5), ('came', 2.5), ('speak', 1.5), ('andher', 1.0),
    ('fish', 0.5), ('allof2', 2.0), ('onlythen', 1.5), ('spring', 1.0), ('count', 3.0))])
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

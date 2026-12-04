"""times.json for Angulimala: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/angulimala/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
WH = json.load(open('src/narration.whisper.json'))
SCRIPT = open('../../scripts/wisdom-angulimala.txt').read().split()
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
    ('hook', 'a bandit who', 0), ('horse', 'outrun a horse', 0), ('walking0', 'who was only walking', 0),
    ('never', 'he never caught', 0),
    ('longago', 'long ago near', 0), ('road', 'a road ran', 0), ('nobody', 'nobody used it', 0),
    ('travellers', 'travellers reached', 0), ('turned', 'and turned back', 0),
    ('forest', 'in that forest', 0), ('named', 'a bandit named', 0), ('noone', 'no one who met', 0),
    ('morning1', 'one morning a monk', 0), ('alone', 'alone', 0), ('robe', 'a robe a bowl', 0),
    ('buddha1', 'it was the buddha', 0),
    ('farmers', 'farmers ran out', 0), ('notway', 'not that way', 0), ('listened', 'he listened', 0),
    ('walkedon', 'then he walked on', 0),
    ('saw', 'angulimala saw him', 0), ('oneman', 'one man with', 0), ('took', 'he took his sword', 0),
    ('ran', 'and ran', 0),
    ('ranas', 'he ran as', 0), ('hurry', 'the monk did not', 0), ('lookback', 'he did not look back', 0),
    ('still', 'and still the gap', 0),
    ('atlast', 'at last angulimala', 0), ('shouted', 'and shouted', 0), ('stop', 'stop monk', 0),
    ('kept', 'the buddha kept walking', 0), ('ihave', 'i have stopped angulimala', 0), ('nowyou', 'now you stop', 0),
    ('youare', 'you are walking', 0), ('how', 'how have you', 0), ('istopped', 'i stopped harming', 0),
    ('running', 'you are the one', 0),
    ('fell', 'the sword fell', 0), ('never2', 'he never picked', 0),
    ('followed', 'angulimala the bandit followed', 0), ('became', 'and became a monk', 0),
    ('most', 'most tellings end', 0), ('hisdid', 'his did not', 0),
    ('village', 'one morning he walked', 0), ('knew', 'the people knew', 0), ('doors', 'doors shut', 0),
    ('stones', 'then the stones', 0),
    ('hurt', 'he came back hurt', 0), ('forgive', 'they will never', 0),
    ('bear', 'bear it', 0), ('inforest', 'in the forest you', 0), ('nowstop', 'now stop running', 0),
    ('next', 'the next morning', 0), ('slowly', 'slowly', 0), ('didnot', 'he did not run', 0),
    ('moment', 'to stop doing harm', 0), ('stay', 'to stay and face', 0),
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


T['_gaps'] = [[sent_end(T[k + '_e']) + 0.2, g] for k, g in (
    ('never', 2.0), ('noone', 1.0), ('walkedon', 0.5), ('still', 1.0), ('stop', 1.5), ('nowyou', 3.0),
    ('running', 1.0), ('never2', 1.5), ('hisdid', 1.0), ('stones', 1.5), ('forgive', 0.5), ('nowstop', 2.5),
    ('didnot', 2.0), ('stay', 3.0))]
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

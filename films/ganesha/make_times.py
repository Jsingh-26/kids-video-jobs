"""times.json for You Are My World: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/ganesha/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
WH = json.load(open('src/narration.whisper.json'))
SCRIPT = open('../../scripts/wisdom-ganesha.txt').read().split()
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
    ('hook', 'two brothers', 0), ('fruit1', 'one fruit', 0), ('ways', 'and two ways around', 0),
    ('high', 'high on mount kailash', 0), ('lived', 'lived shiva and parvati', 0), ('sons', 'and their two sons', 0),
    ('kart1', 'kartikeya was swift', 0), ('peacock1', 'he rode a peacock', 0), ('gan1', 'ganesha with his elephant', 0),
    ('slow', 'was slow and thoughtful', 0), ('mouse1', 'he rode a mouse', 0), ('morning', 'one morning', 0),
    ('sage', 'a wandering sage', 0), ('gift', 'brought them a gift', 0), ('mango', 'a single golden mango', 0),
    ('wisdom', 'this is the fruit', 0), ('cut', 'it cannot be cut', 0), ('only', 'only one may eat', 0),
    ('wanted', 'both sons wanted it', 0), ('test', 'so shiva set a test', 0), ('whoever', 'whoever goes once', 0),
    ('first', 'and returns first', 0), ('kpea', 'was on his peacock', 0), ('forests', 'he flew over forests', 0),
    ('oceans', 'he flew over oceans', 0), ('rest', 'he did not rest once', 0), ('glook', 'looked at his mouse', 0),
    ('mlook', 'the mouse looked at him', 0), ('stood', 'then he stood up', 0), ('walked', 'and walked slowly', 0),
    ('once', 'once', 'walked'), ('satdown', 'and he sat down again', 0), ('notleft', 'you have not even left', 0),
    ('asked', 'you asked me to go', 0), ('myworld', 'you are my world', 0), ('placed', 'placed the mango', 0),
    ('sunset', 'at sunset', 0), ('landed', 'landed dusty', 0), ('saw', 'he saw the fruit', 0),
    ('heard', 'and he heard how', 0), ('shout', 'he did not shout', 0), ('exactly', 'he had done exactly', 0),
    ('real', 'every mile of it', 0), ('crown', 'he took off his crown', 0), ('walkaway', 'and walked away', 0),
    ('south', 'far to the south', 0), ('hill', 'and sat down alone', 0), ('true', 'answer was true', 0),
    ('miles', 'but so were the miles', 0), ('clever', 'a clever answer', 0), ('tell', 'it cannot tell', 0),
    ('left', 'left their mountain', 0), ('crossed', 'they crossed the forests', 0), ('foot', 'came to the foot', 0),
    ('nobring', 'they did not bring', 0), ('saidonly', 'they said only this', 0), ('fruitis', 'you are the fruit', 0),
    ('tamil', 'in tamil nadu', 0), ('name', 'keeps those words', 0), ('palani', 'palani', 0),
    ('twoways', 'there are two ways', 0), ('howfar', 'how far it goes', 0), ('who', 'and who is in it', 0),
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
T['_gaps'] = [[T['ways_e'] + 0.2, 3.2], [T['mouse1_e'] + 0.2, 0.8], [T['satdown_e'] + 0.2, 1.5],
              [T['myworld_e'] + 0.2, 2.4], [T['placed_e'] + 0.2, 1.0], [T['heard_e'] + 0.2, 1.4],
              [T['real_e'] + 0.2, 1.6], [T['hill_e'] + 0.2, 1.6], [T['tell_e'] + 0.2, 1.0],
              [T['fruitis_e'] + 0.2, 3.0], [T['palani_e'] + 0.2, 1.0], [T['who_e'] + 0.2, 2.4]]
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

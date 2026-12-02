"""times.json for The Same Kind of People: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/same-people/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
WH = json.load(open('src/narration.whisper.json'))
SCRIPT = open('../../scripts/wisdom-same-people.txt').read().split()
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
sm = difflib.SequenceMatcher(None, [norm(w) for w in SCRIPT], [norm(w[0]) for w in WH], autojunk=False)
W = [None] * len(SCRIPT)
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op in ('equal', 'replace') and a1 - a0 == b1 - b0:
        for k in range(a1 - a0):
            W[a0 + k] = [SCRIPT[a0 + k], WH[b0 + k][1], WH[b0 + k][2]]
    elif op in ('replace', 'insert') and a1 > a0:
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
    ('hook', 'two men walked', 0), ('notsame', 'they did not arrive', 0),
    ('outside', 'outside that gate', 0), ('tree', 'wide old tree', 0), ('oldman', 'sat an old man', 0),
    ('grand', 'his granddaughter', 0), ('watch', 'watching the road', 0),
    ('first', 'the first traveller', 0), ('slap', 'slapping the dust', 0), ('notgreet', 'he did not', 25),
    ('q1', 'old man what kind', 0), ('studied', 'the old man studied', 0), ('q2', 'what kind of people lived', 35),
    ('cheats', 'cheats and gossips', 0), ('honest', 'not one honest face', 0), ('glad1', 'i was glad to go', 0),
    ('nodded', 'the old man nodded', 0), ('sorry', 'i am sorry', 0), ('same1', 'you will find the same', 0),
    ('grunted', 'the traveller grunted', 0), ('wentin', 'went in through the gate', 0),
    ('hour', 'an hour later', 0), ('second', 'a second traveller came', 0), ('dusty', 'just as dusty', 0),
    ('shade', 'stopped in the shade', 0), ('thanked', 'thanked them for it', 0), ('broke', 'and broke his', 0),
    ('bread', 'piece of bread', 0), ('child1', 'for the child', 0), ('asked', 'then he asked', 0),
    ('q3', 'what kind of people lived', 70), ('smiled', 'the traveller smiled', 0), ('good', 'good people', 0),
    ('hurt', 'it hurt to leave', 0), ('beglad', 'then be glad', 0), ('same2', 'the same kind of people live here', 90),
    ('gone', 'when he had gone', 0), ('frowned', 'the child frowned', 0), ('grandf', 'grandfather', 0),
    ('why', 'why did you give', 0), ('gave', 'i gave them one', 0), ('told', 'i told each man', 0),
    ('notplace', 'it is not the place', 0), ('lookat', 'it is the way', 0),
    ('soitwas', 'and so it was', 0), ('inside', 'inside the gate', 0), ('baker', 'a baker with', 0),
    ('served', 'served both men', 0), ('without', 'without once looking up', 0),
    ('firstsaw', 'the first saw', 0), ('gonemorn', 'he was gone by morning', 0),
    ('secondsaw', 'the second saw', 0), ('tiredman', 'a tired man', 0), ('thanked2', 'and thanked him', 120),
    ('lookedup', 'the baker looked up', 0), ('bsmiled', 'and smiled', 130), ('never', 'that traveller never left', 0),
    ('newtown', 'a road can take', 0), ('neweyes', 'it cannot give', 0), ('subscribe', 'for more wisdom', 0),
]
T = {}
for k, ph, after in KEYS:
    a, b = find(ph, after)
    T[k] = W[a][1]
    # the end runs to the end of the clause (the next word carrying , . ? ! ; : or a closing quote), so a hold,
    # a talking mouth or a cut never lands in the middle of a line (round 1 had "They did not arrive | in the same town")
    while b < len(W) - 1 and not re.search(r'[.,?!;:"]$', W[b][0]):
        b += 1
    T[k + '_e'] = W[b][2]
T['_end'] = round(W[-1][2] + 0.3, 2)
# silent holds the picture adds: (narration time, seconds)
T['_gaps'] = [[T['notsame_e'] + 0.2, 2.6], [T['watch_e'] + 0.2, 0.6], [T['wentin_e'] + 0.2, 1.2],
              [T['same2_e'] + 0.2, 1.4], [T['lookat_e'] + 0.2, 2.4], [T['never_e'] + 0.2, 1.2],
              [T['neweyes_e'] + 0.2, 1.6]]
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

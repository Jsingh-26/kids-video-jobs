"""times.json for This Too Shall Pass: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/too-shall-pass/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
WH = json.load(open('src/narration.whisper.json'))
SCRIPT = open('../../scripts/wisdom-too-shall-pass.txt').read().split()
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
    ('hook', 'one king', 0), ('ring1', 'one plain ring', 0), ('four1', 'and four words', 0), ('worst', 'his worst day', 0),
    ('best', 'and on his best', 0),
    ('longago', 'long ago in persia', 0), ('everything', 'who had everything', 0), ('steady', 'except a steady heart', 0),
    ('proud', 'a good day made', 0), ('broke', 'a bad day broke', 0),
    ('sent', 'so he sent for', 0), ('holy', 'a wandering holy man', 0), ('make', 'make me a ring', 0),
    ('sad', 'one that will make', 0),
    ('came', 'the dervish came back', 0), ('nojewel', 'no jewel', 0), ('only4', 'only four words', 0),
    ('donot', 'do not read them', 0), ('until', 'until you have nowhere', 0),
    ('years', 'years later', 0), ('war', 'war came', 0), ('army', 'army was broken', 0), ('burned', 'his city burned', 0),
    ('night', 'that night he sat', 0), ('nothing', 'a king of nothing', 0),
    ('remembered', 'then he remembered', 0), ('turned', 'he turned it', 0), ('pass1', 'this too shall pass', 0),
    ('smoke', 'the smoke would pass', 0), ('shame', 'the shame would pass', 0), ('even', 'even this night', 0),
    ('stood', 'he stood up', 0), ('walked', 'and walked down', 0),
    ('rebuild', 'it took years', 0), ('morning', 'then one bright', 0), ('rode', 'he rode home', 0),
    ('drums', 'drums', 0), ('flowers', 'flowers falling', 0), ('city', 'a whole city', 0),
    ('lifted', 'he lifted his hand', 0), ('sun', 'the sun caught', 0), ('pass2', 'this too shall pass', 'sun'),
    ('lowered', 'the king lowered', 0), ('silence', 'and rode on in silence', 0),
    ('evening', 'that evening he sent', 0), ('cruel', 'your ring is cruel', 0), ('onhill', 'on the hill', 0),
    ('today', 'today it took', 0),
    ('tooknot', 'it took nothing', 0), ('oldman', 'said the old man', 0), ('twice', 'it only told you', 0),
    ('goback', 'so go back out', 0),
    ('balcony', 'the king went out', 0), ('dance', 'he watched his people', 0), ('lastlamp', 'until the last lamp', 0),
    ('sorrow', 'sorrow passes', 0), ('comfort', 'that is a comfort', 0), ('joy', 'joy passes too', 0),
    ('look', 'that is why we look', 0),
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


T['_gaps'] = [[T['best_e'] + 0.2, 1.0], [T['broke_e'] + 0.2, 0.4], [sent_end(T['only4_e']) + 0.2, 0.6],
              [T['until_e'] + 0.2, 0.5], [T['nothing_e'] + 0.2, 1.4], [T['pass1_e'] + 0.2, 2.6],
              [T['walked_e'] + 0.2, 0.6], [T['city_e'] + 0.2, 0.4], [T['pass2_e'] + 0.2, 2.6],
              [T['silence_e'] + 0.2, 1.2], [T['today_e'] + 0.2, 0.4], [sent_end(T['goback_e']) + 0.2, 2.0],
              [T['lastlamp_e'] + 0.2, 2.0], [T['look_e'] + 0.2, 2.2]]
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

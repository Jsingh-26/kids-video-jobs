"""times.json for One Breath Apart: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/same-people/: python3 make_times.py"""
import difflib, json, re
# captions and timing use the script's own words, timed from Whisper's word timestamps (Whisper mishears a few:
# "greet" as "breed", "traveller" as "traveler"; Gemini confirmed the take says the script's words)
WH = json.load(open('src/narration.whisper.json'))
SCRIPT = open('../../scripts/wisdom-one-breath.txt').read().split()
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
    ('hook', 'a sword', 0), ('question', 'a question', 0), ('breath', 'and one breath', 0),
    ('longago', 'long ago in japan', 0), ('climbed', 'a samurai climbed', 0), ('fought', 'he had fought', 0),
    ('afraid', 'he was afraid', 0), ('seen', 'but he had seen', 0), ('night', 'and at night', 0),
    ('waiting', 'what is waiting', 0), ('garden', 'in the temple garden', 0), ('sweeping', 'an old monk was', 0),
    ('name', 'his name was', 0), ('people', 'people said', 0), ('bowed', 'the samurai bowed', 0),
    ('master', 'master is there', 0), ('hell1', 'is there really a hell', 0), ('went', 'hakuin went on', 0),
    ('who', 'who is asking', 0), ('iam', 'i am a samurai', 0), ('guard', 'i guard the', 0),
    ('looked', 'the old man looked', 0), ('laughed', 'and he laughed', 0), ('you', 'you a samurai', 0),
    ('beggar', 'what lord would', 0), ('closed', 'hand closed on', 0), ('ah', 'ah so you', 0),
    ('dull', 'i expect it', 0), ('burned', 'his face burned', 0), ('hard', 'his breath came', 0),
    ('flew', 'the sword flew', 0), ('rose', 'and rose high', 0), ('notstep', 'did not step back', 0),
    ('broom', 'he did not even', 0), ('lookedup', 'he looked up into', 0), ('gatehell', 'this is the gate of hell', 0),
    ('stopped', 'the sword stopped', 0), ('saw', 'the samurai saw', 0), ('felt', 'he felt the fire', 0),
    ('understood', 'and he understood', 0), ('notmock', 'the old man had not', 0), ('risked', 'he had risked', 0),
    ('lowered', 'slowly he lowered', 0), ('slid', 'he slid it home', 0), ('bowdeep', 'and he bowed', 0),
    ('smiled', 'hakuin smiled', 0), ('gateheaven', 'and this is the gate of heaven', 0),
    ('climbedmt', 'the samurai had climbed', 0), ('found', 'he found both', 0), ('feet', 'and he had not moved', 0),
    ('die', 'we do not have to die', 0), ('apart', 'heaven and hell are one', 0), ('subscribe', 'for more wisdom', 0),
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
T['_gaps'] = [[T['breath_e'] + 0.2, 3.4], [T['waiting_e'] + 0.2, 1.5], [T['dull_e'] + 0.2, 1.0],
              [T['gatehell_e'] + 0.2, 2.5], [T['stopped_e'] + 0.2, 2.0], [T['bowdeep_e'] + 0.2, 1.5],
              [T['gateheaven_e'] + 0.2, 3.0], [T['feet_e'] + 0.2, 1.0], [T['apart_e'] + 0.2, 3.5]]
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

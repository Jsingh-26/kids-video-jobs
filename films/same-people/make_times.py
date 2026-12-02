"""times.json for The Same Kind of People: key moments (narration seconds) from the narration's word timings,
plus the silent holds the film adds (gaps). Run from films/same-people/: python3 make_times.py"""
import json
W = json.load(open('src/narration.words.json'))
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
    ('first', 'the first traveler', 0), ('slap', 'slapping the dust', 0), ('notgreet', 'he did not', 25),
    ('q1', 'old man what kind', 0), ('studied', 'the old man studied', 0), ('q2', 'what kind of people lived', 35),
    ('cheats', 'cheats and gossips', 0), ('honest', 'not one honest face', 0), ('glad1', 'i was glad to go', 0),
    ('nodded', 'the old man nodded', 0), ('sorry', 'i am sorry', 0), ('same1', 'you will find the same', 0),
    ('grunted', 'the traveler grunted', 0), ('wentin', 'went in through the gate', 0),
    ('hour', 'an hour later', 0), ('second', 'a second traveler came', 0), ('dusty', 'just as dusty', 0),
    ('shade', 'stopped in the shade', 0), ('thanked', 'thanked them for it', 0), ('broke', 'and broke his', 0),
    ('bread', 'piece of bread', 0), ('child1', 'for the child', 0), ('asked', 'then he asked', 0),
    ('q3', 'what kind of people lived', 70), ('smiled', 'the traveler smiled', 0), ('good', 'good people', 0),
    ('hurt', 'it hurt to leave', 0), ('beglad', 'then be glad', 0), ('same2', 'the same kind of people live here', 90),
    ('gone', 'when he had gone', 0), ('frowned', 'the child frowned', 0), ('grandf', 'grandfather', 0),
    ('why', 'why did you give', 0), ('gave', 'i gave them one', 0), ('told', 'i told each man', 0),
    ('notplace', 'it is not the place', 0), ('lookat', 'it is the way', 0),
    ('soitwas', 'and so it was', 0), ('inside', 'inside the gate', 0), ('baker', 'a baker with', 0),
    ('served', 'served both men', 0), ('without', 'without once looking up', 0),
    ('firstsaw', 'the first saw', 0), ('gonemorn', 'he was gone by morning', 0),
    ('secondsaw', 'the second saw', 0), ('tiredman', 'a tired man', 0), ('thanked2', 'and thanked him', 120),
    ('lookedup', 'the baker looked up', 0), ('bsmiled', 'and smiled', 130), ('never', 'that traveler never left', 0),
    ('newtown', 'a road can take', 0), ('neweyes', 'it cannot give', 0), ('subscribe', 'for more wisdom', 0),
]
T = {}
for k, ph, after in KEYS:
    a, b = find(ph, after)
    T[k] = W[a][1]
    T[k + '_e'] = W[b][2]
T['_end'] = round(W[-1][2] + 0.3, 2)
# silent holds the picture adds: (narration time, seconds)
T['_gaps'] = [[T['notsame_e'] + 0.2, 2.6], [T['watch_e'] + 0.2, 0.6], [T['wentin_e'] + 0.2, 1.2],
              [T['same2_e'] + 0.2, 1.4], [T['lookat_e'] + 0.2, 2.4], [T['never_e'] + 0.2, 1.2],
              [T['neweyes_e'] + 0.2, 1.6]]
json.dump(T, open('src/times.json', 'w'), indent=1)
g = sum(x[1] for x in T['_gaps'])
print(len(KEYS), 'keys; narration end', T['_end'], '; holds', g, '; film about', round(T['_end'] + 3.6 + g + 4.0, 1), 's')

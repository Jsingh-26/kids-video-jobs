"""src/narration.words.json for Myths in Ink film 1: the script's own words (scripts/myths-persephone-pN.txt, in order),
each timed from Whisper's word timestamps (src/narration.whisper.json, on the joined voice). While parts are still
missing, Whisper ran on the partial join of p1..pk, and only those parts' words are written.
Run from films/persephone/: python3 make_words.py"""
import difflib, json, re, os
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '..', '..'))
J = json.load(open(os.path.join(H, 'src', 'narration.whisper.json')))
WH = J['words'] if isinstance(J, dict) else J
offs = json.load(open(os.path.join(R, 'audio', 'persephone', 'offsets.json')))   # [[part, start, dur]] of the join
k = len(offs) if 'partial' in (J.get('source', '') if isinstance(J, dict) else '') or True else 0
n_parts = len([f for f in os.listdir(os.path.join(R, 'scripts')) if re.match(r'myths-persephone-p\d+\.txt$', f)])
k = len(offs)
SCRIPT, PART = [], []
for p in range(1, k + 1):
    ws = open(os.path.join(R, 'scripts', f'myths-persephone-p{p}.txt')).read().split()
    SCRIPT += ws; PART += [p] * len(ws)
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))
sm = difflib.SequenceMatcher(None, [norm(w) for w in SCRIPT], [norm(w[0]) for w in WH], autojunk=False)
W = [None] * len(SCRIPT)
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op in ('equal', 'replace') and a1 - a0 == b1 - b0:
        for i in range(a1 - a0):
            W[a0 + i] = [SCRIPT[a0 + i], WH[b0 + i][1], WH[b0 + i][2]]
    elif a1 > a0:
        st = WH[b0][1] if b1 > b0 else (WH[b0 - 1][2] if b0 > 0 else 0.0)
        en = WH[b1 - 1][2] if b1 > b0 else (WH[b0][1] if b0 < len(WH) else st + 0.4 * (a1 - a0))
        for i in range(a1 - a0):
            W[a0 + i] = [SCRIPT[a0 + i], round(st + (en - st) * i / (a1 - a0), 2), round(st + (en - st) * (i + 1) / (a1 - a0), 2)]
    if op != 'equal':
        print(op, ' '.join(SCRIPT[a0:a1]), '<-', ' '.join(w[0] for w in WH[b0:b1]))
# repair: Whisper sometimes drops a part's first words (it heard '1914.' and skipped 'After the Hymn'), and the
# alignment then spreads them over the previous part's tail; words timed before their own part began are re-spread
# from just after the part's start to the part's first correctly timed word
for p, st, du in offs:
    idx = [i for i in range(len(W)) if PART[i] == p]
    bad_i = [i for i in idx if W[i][1] < st + 0.05]
    if bad_i:
        good = [i for i in idx if i not in bad_i]
        nxt = W[good[0]][1] if good else st + du
        a = st + 0.3
        n = len(bad_i)
        for j, i in enumerate(bad_i):
            W[i][1] = round(a + (nxt - a) * j / n, 2)
            W[i][2] = round(a + (nxt - a) * (j + 0.9) / n, 2)
        print(f'p{p}: re-spread {n} word(s) after the part start')
# sanity: each part's first word must fall inside that part's span in the join
bad = 0
for p, st, du in offs:
    i = PART.index(p)
    if not (st - 0.3 <= W[i][1] <= st + du):
        print(f'p{p}: first word at {W[i][1]} outside its part [{st}, {st + du}]'); bad += 1
json.dump(W, open(os.path.join(H, 'src', 'narration.words.json'), 'w'))
print(f'{len(W)} words for p1..p{k} of {n_parts}; {bad} parts out of place')

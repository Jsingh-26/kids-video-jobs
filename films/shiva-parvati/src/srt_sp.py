"""English captions from the aligned words -> what-do-you-see.en.srt (video timeline)"""
import json, os, re
import film_sp as F

W = json.load(open('narration.words.json'))


def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def wrap(u, n=40):
    if len(u) <= n:
        return u
    words = u.split(); best = None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        sc = max(len(a), len(b)) + (0 if a[-1] in ',.!?;:"' else 3)
        if best is None or sc < best[0]:
            best = (sc, a + '\n' + b)
    return best[1]


cues, cur = [], []
for k, (w, a, e) in enumerate(W):
    cur.append((w, a, e))
    text = ' '.join(x[0] for x in cur)
    end_sent = bool(re.search(r'[.!?]["”]?$', w))
    soft = bool(re.search(r'[,;:]["”]?$', w))
    nxt = W[k + 1] if k + 1 < len(W) else None
    gap = (nxt[1] - e) if nxt else 9
    if nxt is None or (end_sent and len(text) > 18) or (len(text) > 44 and soft) or (gap > 0.7 and len(text) > 10):
        cues.append(cur); cur = []
    elif len(text) > 80:
        cut = max([i for i, x in enumerate(cur[:-1]) if re.search(r'[,;:.!?]["”]?$', x[0])] or [len(cur) // 2])
        cues.append(cur[:cut + 1]); cur = cur[cut + 1:]
if cur:
    cues.append(cur)

out = []
for i, c in enumerate(cues):
    a = F.v(c[0][1]); e = F.v(c[-1][2]) + 0.3
    if i + 1 < len(cues):
        e = min(e, F.v(cues[i + 1][0][1]) - 0.04)
    e = max(e, a + 1.0)
    txt = ' '.join(x[0] for x in c).replace('...', '…')
    out.append(f'{i + 1}\n{ts(a)} --> {ts(e)}\n{wrap(txt)}\n')
open(os.environ.get('SRT_OUT', 'what-do-you-see.en.srt'), 'w').write('\n'.join(out))
print(len(cues), 'cues')
print('\n'.join(out[:6])); print('...'); print('\n'.join(out[-4:]))

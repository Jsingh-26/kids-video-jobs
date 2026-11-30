"""Film timeline of What Do You See? from times.json (narration time n -> video time v(n)); no drawing code."""
import json, os
TIMES = json.load(open(os.environ.get('SP_TIMES') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src', 'times.json')))
NOFF = 3.6
TAIL = 3.6
GAPS = TIMES['_gaps']


def T(key):
    return TIMES[key]


def v(n):
    return n + NOFF + sum(g for (at, g) in GAPS if n > at)


DUR = v(TIMES['_end']) + TAIL

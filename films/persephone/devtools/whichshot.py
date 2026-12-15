# Run from films/persephone/src: python3 ../devtools/whichshot.py <film seconds>... (names the shot at each time)
import sys; sys.path.insert(0,'.')
import myth
S=myth.film()
for a in sys.argv[1:]:
    t=float(a)
    for sh in S:
        e=sh.end or sh.start+5
        if sh.start<=t<e: print(a, '->', sh.name, 'u=%.2f'%(t-sh.start)); break

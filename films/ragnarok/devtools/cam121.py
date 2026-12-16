import sys; sys.path.insert(0,'.')
import myth
S=myth.film()
for sh in S:
    if sh.name.startswith('121-122'):
        C=sh.build()
        for n in range(int(12.2*24),int(12.8*24)): print('%.3f'%(n/24), ['%.2f'%x for x in C.cam(n/24)])

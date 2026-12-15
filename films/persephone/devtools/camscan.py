# Run from films/persephone/src: python3 ../devtools/camscan.py (lists one-frame camera jumps and fast moves)
import sys; sys.path.insert(0,'.')
import myth
S=myth.film()
for sh in S:
    C=sh.build()
    if not callable(C.cam): continue
    dur=(sh.end or sh.start+5)-sh.start
    v=[C.cam(n/24) for n in range(int(dur*24)+1)]
    sp=[0]+[abs(v[i][0]-v[i-1][0])*1000+((v[i][1]-v[i-1][1])**2+(v[i][2]-v[i-1][2])**2)**.5 for i in range(1,len(v))]
    for i in range(1,len(sp)-1):
        if sp[i]>8 and sp[i]>3*max(sp[i-1],sp[i+1],1):
            print('%.2f %s u=%.2f sp=%.1f nb=%.1f/%.1f'%(sh.start+i/24,sh.name,i/24,sp[i],sp[i-1],sp[i+1]))
    mx=max(sp)
    if mx>30: print('   fast: %s max %.0f'%(sh.name,mx))

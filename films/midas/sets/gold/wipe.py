"""Any moment of the gold wipe from the two clean plates only (no new render).
usage: python wipe.py plate_g000.exr plate_g100.exr OUT_%03d.png [n=24]   (plates made with exr=1, same camera, size and seed)
In the g100 plate the AOV 'front' holds R = when this point turns (0..1), G = 1 where the thing itself is (0 on cloth, room, other things).
The same three maps can drive the wipe in WebGL: a = G*smoothstep(R-.01, R+.01, t) + (1-G)*t ; picture = mix(plate0, plate1, a)"""
import sys, numpy as np, bpy, miniexr, post
from scipy.ndimage import median_filter
def main(p0,p1,out,n=24,**k):
    a,b=miniexr.rgb(p0),miniexr.rgb(p1); f=miniexr.rgb(p1,'front'); cov=np.clip(f[...,1],0,1); R=median_filter(f[...,0]/np.maximum(f[...,2],1e-3),3); W=.02
    for i in range(int(n)):
        t=(i+.5)/int(n); g=t*(1+2*W)-W; m=np.clip((g-R)/W+.5,0,1); m=m*m*(3-2*m); w=(cov*m+(1-cov)*t)[...,None]; post.save(post.finish((a*(1-w)+b*w)[::-1].copy(),i,ev=float(k.get('ev',0)),sat=1.06,grain=.012,bloom=.8),out%i,'AgX - Medium High Contrast')
if __name__=='__main__': main(*sys.argv[1:4],**dict(x.split('=') for x in sys.argv[4:]))

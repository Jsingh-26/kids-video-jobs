"""Finish a linear render: lens bloom and veil, slight lens softness at the edges, grain, film curve. usage: post.py in.exr out.png [ev=] [sat=] [frame=]"""
import bpy, sys, numpy as np, os
from scipy.ndimage import gaussian_filter, zoom
def load(p,keep=0.):
    """linear rgb from a plain EXR, or from a multilayer one where the noisy picture can be mixed back in (keep 0..1) if the OpenEXR module is there"""
    if keep>0:
        import OpenEXR
        with OpenEXR.File(os.path.abspath(p)) as f:
            c={q.name():list(q.channels.values())[0].pixels for q in f.parts}; n=c.get('ViewLayer.Noisy Image'); m=c.get('ViewLayer.Combined')
            if n is not None and m is not None: return (n[...,:3]*keep+m[...,:3]*(1-keep)).astype(np.float32)[::-1]
    im=bpy.data.images.load(os.path.abspath(p)); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[...,:3]
def blur(a,s):
    k=max(1,int(s/3)); b=a[::k,::k] if k==1 else np.stack([gaussian_filter(a[...,c],k*.5)[::k,::k] for c in range(3)],-1); b=np.stack([gaussian_filter(b[...,c],s/k,mode='nearest') for c in range(3)],-1)
    if k>1: from PIL import Image; b=np.stack([np.asarray(Image.fromarray(b[...,c].astype(np.float32)).resize((a.shape[1],a.shape[0]),Image.BICUBIC)) for c in range(3)],-1)
    return b
def finish(a,frame,ev=0.,sat=1.08,grain=.020,bloom=1.,wb=(1.,1.,1.)):
    import os; grain=float(os.environ.get('GLOW_GRAIN',grain))   # GLOW_GRAIN=0 for plates that will be moved (grain is added per film frame)
    h,w,_=a.shape; s=w/1920; hi=np.minimum(a,260.); g=sum(k*blur(hi,r*s) for k,r in((.040,5),(.030,16),(.022,55),(.020,170),(.016,420)))*bloom; a=a*(1-.10*bloom)+g; a=a*np.array(wb,np.float32)
    y,x=np.mgrid[0:h,0:w]; r2=((x-w/2)/(w/2))**2+((y-h/2)/(w/2))**2; a=a*(1-.16*r2)[...,None]; L=(a@np.array([.2126,.7152,.0722]))[...,None]; a=np.maximum(L+(a-L)*sat,0)*2**ev
    n=np.random.default_rng(1000+frame).normal(size=(h,w,3)).astype(np.float32); n=np.stack([gaussian_filter(n[...,c],.62*max(s,.5)) for c in range(3)],-1); n/=n.std(); n=n*.55+n.mean(-1,keepdims=True)*.6; L=(a@np.array([.2126,.7152,.0722]))[...,None]; return a*(1+grain*n*1.9*(.18/(L+.18))**.30)
def save(a,p,look):
    sc=bpy.context.scene; h,w,_=a.shape; im=bpy.data.images.new('o',w,h,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'; im.pixels.foreach_set(np.concatenate([a,np.ones((h,w,1))],-1).astype(np.float32).ravel()); sc.view_settings.view_transform='AgX'; sc.view_settings.look=look; sc.view_settings.exposure=0; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='8'; im.save_render(os.path.abspath(p),scene=sc); bpy.data.images.remove(im)
if __name__=='__main__':
    O=dict(a.split('=') for a in sys.argv[3:]); f=int(O.pop('frame',0)); look=O.pop('look','AgX - Medium High Contrast'); wb=tuple(float(v) for v in O.pop('wb','1/1/1').split('/')); save(finish(load(sys.argv[1],float(O.pop('keep',0))),f,wb=wb,**{k:float(v) for k,v in O.items()}),sys.argv[2],look)

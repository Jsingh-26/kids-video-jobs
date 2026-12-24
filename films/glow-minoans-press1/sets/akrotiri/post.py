"""Linear finish: window bloom, soft vignette, optional grain; then AgX through Blender's own colour management."""
import bpy, numpy as np, cv2
def finish(src,out,S,bloom=.06,grain=0.,vig=.16,raw=None,dn=.8,sharp=1.,sat=1.):
    im=bpy.data.images.load(src); im.colorspace_settings.name='Linear Rec.709'; w,h=im.size; p=np.empty(w*h*4,np.float32); im.pixels.foreach_get(p); p=p.reshape(h,w,4); c=np.clip(p[...,:3],0,60)
    if raw is not None and dn<1:                    # keep a share of the raw render's fine texture (single bright dots removed first)
        q=np.clip(raw,0,60); m=cv2.medianBlur(q,3); q=np.where(np.abs(q-m)>.45*m+.02,m,q); c=c*dn+q*(1-dn)
    if sharp>0:                                     # crisp fine relief and a little local contrast, worked on log light so no halo burns out
        l=np.log(c.mean(2)+1e-3); s1=cv2.GaussianBlur(l,(0,0),.00075*w); s2=cv2.GaussianBlur(l,(0,0),.010*w); d=np.clip(.55*(l-s1),-.18,.18)+np.clip(.16*(l-s2),-.14,.14); c=c*np.exp(sharp*d)[...,None]
    if sat!=1: y_=(c@np.array([.2126,.7152,.0722],np.float32))[...,None]; c=np.maximum(y_+(c-y_)*sat,0)
    if bloom>0:
        b=0
        for s,k in((.006,.5),(.02,.3),(.07,.2)): b=b+k*cv2.GaussianBlur(np.minimum(c,8),(0,0),s*w)
        c=c*(1-bloom)+b*bloom
    if vig>0: y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; c=c*(1-vig*np.clip((x*x+y*y)/2,0,1)**1.3)[...,None].astype(np.float32)
    if grain>0: n=np.random.default_rng(1).normal(0,1,(h,w,1)).astype(np.float32); c=c*(1+grain*cv2.GaussianBlur(n,(0,0),.7)[...,None])
    p[...,:3]=c; p[...,3]=1; o=bpy.data.images.new('fin',w,h,float_buffer=True,alpha=False); o.colorspace_settings.name='Linear Rec.709'; o.pixels.foreach_set(p.ravel()); o.update()
    I=S.render.image_settings; I.file_format='JPEG' if out.lower().endswith(('jpg','jpeg')) else 'PNG'; I.color_mode='RGB'; I.quality=93
    if I.file_format=='PNG': I.color_depth='16' if False else '8'
    o.save_render(out,scene=S)

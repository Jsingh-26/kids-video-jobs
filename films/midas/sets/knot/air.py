"""Dusty light: the shaft of sun that comes through the doorway, integrated along every camera ray up to the depth of the picture.
Noise free and quick, and it sits at the right depth. Shadowed by the knot, the yoke and the wheels."""
import numpy as np
from util import fbm
def shaft(img,Z,cam,lens,loc_m,door,sun,occ,strength=1.,col=(1.,.80,.56),amb=(.60,.50,.42),density=.05,steps=56,far=14.,noise=.55):
    """img linear h,w,3 bottom-up; Z along the view axis, bottom-up; cam = 4x4 matrix; door=(cx,halfw,height,wall_y); sun=unit travel direction; occ=list of (p,q,r) capsules"""
    from scipy.ndimage import gaussian_filter,map_coordinates,median_filter
    h,w=Z.shape
    md=median_filter(Z,max(3,2*(h//270)+1)); Z=np.where(Z<md*.93,md,Z)                             # floating specks of dust must not cut holes in the haze
    k=max(1,h//300); hh,ww=h//k,w//k; M=np.array(cam); y,x=np.mgrid[0:hh,0:ww]; u=((x+.5)/ww-.5)*36./lens; v=((y+.5)/hh-.5)*36./lens*h/w; d=np.stack([u,v,-np.ones_like(u)],-1)@M[:3,:3].T; o=M[:3,3]; sun=np.asarray(sun,float); dz=far/steps; cs=[np.zeros((hh,ww),np.float32)]; ct=[np.zeros((hh,ww),np.float32)]
    for i in range(steps):                                                    # slices from the lens outward, so near and far edges stay crisp
        p=o+d*((i+.5)*dz); a=(p[...,1]-door[3])/sun[1]; q=p-sun*a[...,None]; e=.06+dz*.25
        lit=np.clip((door[1]-np.abs(q[...,0]-door[0]))/e+.5,0,1)*np.clip((door[2]-q[...,2])/e+.5,0,1)*(p[...,1]<door[3])*(p[...,2]>0)
        for A,B,r in occ:
            A,B=np.array(A,float),np.array(B,float); ab=B-A; c=p-A; c=c-(c@sun)[...,None]*sun; ab2=ab-(ab@sun)*sun; s=np.clip((c@ab2)/(ab2@ab2+1e-9),0,1); dist=np.linalg.norm(c-s[...,None]*ab2,axis=-1); lit=lit*np.where(((p-A)@sun)>0,np.clip((dist-r)/.03+.5,0,1),1)
        m=lit>0; nn=np.ones((hh,ww))
        if m.any(): nn[m]=np.clip(1+noise*2*fbm(p[m]*1.5,3,.55,5),.15,3)
        cs.append(cs[-1]+(gaussian_filter(lit*nn,1.)*dz).astype(np.float32)); ct.append(ct[-1]+(dz*np.exp(-((p[...,1]-door[3])/4.5)**2)).astype(np.float32))
    cs,ct=np.stack(cs),np.stack(ct); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); at=[np.minimum(Z,far)/dz,(yy+.5)/k-.5,(xx+.5)/k-.5]; S=map_coordinates(cs,at,order=1,mode='nearest'); T=map_coordinates(ct,at,order=1,mode='nearest')
    S,T=gaussian_filter(S,h/600),gaussian_filter(T,h/600)                      # soft edges for out-of-focus outlines
    out=img*np.exp(-density*.5*np.minimum(Z,far))[...,None]+strength*density*(np.maximum(S,0)[...,None]*np.array(col)*3.2+np.maximum(T,0)[...,None]*np.array(amb)*.16); return out.astype(np.float32)

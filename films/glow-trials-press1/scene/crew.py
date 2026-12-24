"""Two small backlit figures. Built from tapered limbs and voxel-merged, so they read as cloth and bodies at ~60 px."""
import numpy as np, math, bpy
from util import *; from cfg import *
def limb(a,b,r0,r1,mid=None,n=9):
    a,b=np.array(a,float),np.array(b,float); q=np.linspace(0,1,n)[:,None]; m=(a+b)/2 if mid is None else np.array(mid,float); P=(1-q)**2*a+2*q*(1-q)*(2*m-(a+b)/2)+q*q*b; return tube(P,np.interp(q[:,0],[0,1],[r0,r1])*(1+.12*np.sin(np.pi*q[:,0])),10)
def ball(c,r,sq=(1,1,1),n=12): th=np.linspace(.02,np.pi-.02,n); return tube(np.array(c)+np.c_[0*th,0*th,-np.cos(th)*r*sq[2]],np.sin(th)*r,12)
def body(J,name,ship,skin,cloth):
    P=[ball(J['head'],.108,(1,1,1.22)),limb(np.array(J['head'])-[0,0,.10],J['neck'],.058,.066),limb(J['neck'],J['hip'],.155,.150,J.get('spine')),limb(J['neck']+np.array([0,.0,-.05]),J['shL'],.085,.075),limb(J['neck']+np.array([0,0,-.05]),J['shR'],.085,.075)]
    for s in 'LR': P+=[limb(J['sh'+s],J['el'+s],.056,.045),limb(J['el'+s],J['ha'+s],.044,.032),ball(J['ha'+s],.045)]
    v,f,u,_=merge(P); o=obj(name,v,f,skin,ship,u); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.018; m.use_smooth_shade=True; m2=o.modifiers.new('s','SMOOTH'); m2.factor=.6; m2.iterations=5
    K=[]; q=np.linspace(0,1,14); h=np.array(J['hip'],float); a=np.linspace(0,2*np.pi,40,endpoint=False)
    # tunic: shoulder to knee, with folds, one shoulder bare
    top=np.array(J['neck'],float)-[0,0,.10]; bot=np.array(J['hem'],float); C=(1-q)[:,None]**2*top+2*(q*(1-q))[:,None]*h+(q**2)[:,None]*bot; r=np.interp(q,[0,.35,.5,1],[.15,.185,.18,.27]); R=r[:,None]*(1+(.03+.10*q[:,None])*np.sin(a*7+q[:,None]*2)+.05*q[:,None]*np.sin(a*11+1)); V=np.stack([C[:,None,0]+R*np.cos(a),C[:,None,1]+R*np.sin(a)*1.1,np.broadcast_to(C[:,None,2],R.shape)],-1); obj(name+'_tunic',V.reshape(-1,3),gridfaces(14,40,wrap=True),cloth,ship)
    hr=ball(np.array(J['head'])+[-.018,0,.028],.118,(1,1,1.1)); return obj(name+'_hair',*hr[:2],HAIR,ship)
HAIR=None
def build(ship,spar):
    global HAIR
    import hull
    HAIR=hull.plain('hair',(.010,.007,.005),(.03,.02,.014),9.); skin=hull.plain('skin',(.17,.085,.045),(.25,.13,.075),4.,rough=.55,dist=.003); cl=hull.plain('wool',(.20,.135,.08),(.34,.26,.17),6.)
    x,y,z=-5.35,-.55,1.12   # helmsman stands at the starboard quarter (away from camera is -y? the camera side is port)
    J=dict(head=[x+.05,y+.02,z+1.56],neck=[x+.01,y,z+1.38],hip=[x-.03,y,z+.86],hem=[x-.05,y,z+.42],shL=[x+.02,y+.19,z+1.31],shR=[x+.02,y-.19,z+1.31],elL=[x+.17,y+.33,z+1.08],haL=[x+.30,y+.22,z+1.02],elR=[x+.10,y-.36,z+1.05],haR=[x+.27,y-.30,z+.98]); helm=body(J,'helm',ship,skin,cl)
    x,y,z=4.0,.05,1.0       # seated forward, facing the bow
    J=dict(head=[x+.10,y,z+.98],neck=[x+.02,y,z+.80],hip=[x-.12,y,z+.28],hem=[x+.18,y,z+.10],spine=[x-.13,y,z+.55],shL=[x+.03,y+.19,z+.73],shR=[x+.03,y-.19,z+.73],elL=[x+.17,y+.26,z+.48],haL=[x+.34,y+.12,z+.42],elR=[x+.15,y-.27,z+.48],haR=[x+.33,y-.10,z+.40]); body(J,'bowman',ship,skin,cl)
    # quarter rudder on the camera side, on a stanchion, with its tiller
    parts=[tube([[-5.55,1.42,2.75],[-6.35,2.02,-1.35]],[.055,.065],10)]; 
    q=np.linspace(0,1,14); bl=np.array([-5.98,1.75,.55])+(np.array([-6.5,2.13,-2.1])-np.array([-5.98,1.75,.55]))*q[:,None]; parts.append(tube(bl,.05+.20*np.sin(np.pi*np.clip(q*.9+.06,0,1))**.7,10,flat=.28)); parts.append(tube([[-5.45,1.36,.9],[-5.60,1.46,2.35]],[.06,.05],8)); parts.append(tube([[-5.56,1.43,2.66],[-5.10,-.25,2.18]],[.030,.022],8))
    v,f,u,p=merge(parts); obj('rudder',v,f,spar,ship,u,attrs={'part':p+40})

"""Two small backlit figures. Built from tapered limbs and voxel-merged, so they read as cloth and bodies at ~60 px."""
import numpy as np, math, bpy
from util import *; from cfg import *
def limb(a,b,r0,r1,mid=None,n=9):
    """a tapered, slightly full limb with round closed ends"""
    a,b=np.array(a,float),np.array(b,float); q=np.linspace(0,1,n)[:,None]; m=(a+b)/2 if mid is None else np.array(mid,float); P=(1-q)**2*a+2*q*(1-q)*(2*m-(a+b)/2)+q*q*b; r=np.interp(q[:,0],[0,1],[r0,r1])*(1+.12*np.sin(np.pi*q[:,0]))
    d0=P[0]-P[1]; d0/=np.linalg.norm(d0); d1=P[-1]-P[-2]; d1/=np.linalg.norm(d1); e=np.array([.35,.7,.92,.999]); c=np.sqrt(1-e*e)
    return tube(np.r_[(P[0]+d0*r[0]*e[:,None])[::-1],P,P[-1]+d1*r[-1]*e[:,None]],np.r_[(r[0]*c)[::-1],r,r[-1]*c],12)
def ball(c,r,sq=(1,1,1),n=12): th=np.linspace(.02,np.pi-.02,n); return tube(np.array(c)+np.c_[0*th,0*th,-np.cos(th)*r*sq[2]],np.sin(th)*r,12)
def human(name,ship,at,face,J,skin,cloth):
    """a lean man 1.66 m tall. J gives joints in his own frame (x forward, y left, z up from the soles); at = feet, face = turn about z"""
    piv=bpy.data.objects.new(name+'_feet',None); bpy.context.scene.collection.objects.link(piv); piv.parent=ship; piv.location=at; piv.rotation_mode='ZXY'; piv['face']=face; W=lambda V:V; ship=piv; me_={'piv':piv,'seed':len(MEN)*2.1}; MEN.append(me_); g=lambda k:np.array(J[k],float)
    P=[]; el=lambda c,r:P.append((lambda t:(np.asarray(t[0])*np.array(r)+np.asarray(c),t[1],t[2]))(ball((0,0,0),1.,n=16))); hd,nk,ch,pv=g('head'),g('neck'),g('chest'),g('pelvis')
    el(hd+[-.012,0,.03],(.098,.076,.095)); el(hd+[.030,0,-.045],(.060,.052,.070)); el(hd+[.092,0,-.012],(.018,.012,.022)); el(hd+[.052,0,-.100],(.045,.042,.055))
    P.append(limb(hd-[.02,0,.06],nk,.050,.058)); el(ch+[0,0,.02],(.108,.150,.150)); el(ch+[0,0,.10],(.075,.175,.060)); P.append(limb(ch+[0,0,-.03],pv,.112,.112)); el(pv,(.115,.150,.105))
    for s in 'LR':
        sh,eb,ha,hp,kn,an=g('sh'+s),g('el'+s),g('ha'+s),g('hp'+s),g('kn'+s),g('an'+s); P.append(limb(nk-[0,0,.03],sh,.055,.060)); el(sh,(.062,.062,.066)); P+=[limb(sh,eb,.058,.046),limb(eb,ha,.049,.030)]; d=(ha-eb)/np.linalg.norm(ha-eb); P.append(limb(ha,ha+d*.085,.037,.026))
        P+=[limb(hp,kn,.085,.055),limb(kn,an,.058,.036,(kn+an)/2+[-.022,0,.05]),limb(an+[-.04,0,-.04],an+[.17,0,-.055],.036,.026)]
    v,f,u,_=merge(P); o=obj(name,W(v),f,skin,ship,u); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.011; m.use_smooth_shade=True; m2=o.modifiers.new('s','SMOOTH'); m2.factor=.5; m2.iterations=6
    # wrapped kilt, waist to above the knee, with folds and a loose front edge
    q=np.linspace(0,1,18); a=np.linspace(0,2*np.pi,72,endpoint=False); lo=(g('knL')+g('knR'))/2+[.0,0,.10]; C=pv+[0,0,.12]+(lo-pv-[0,0,.12])*q[:,None]; sp=abs(g('knL')[0]-g('knR')[0])/2; rx=np.interp(q,[0,.25,1],[.122,.135,.120+sp]); ry=np.interp(q,[0,.25,1],[.140,.162,.178]); sd=me_['seed']
    def kilt(t):   # the wind comes from behind: the front edge lifts and snaps, the back presses on the legs
        fold=1+(.012+.050*q[:,None])*np.sin(a*9+q[:,None]*1.6)+.03*q[:,None]*np.sin(a*17+2); hem=.035*np.sin(a*2+1)+.012*np.sin(a*9); fr=np.clip(np.cos(a-.35),0,1)**2*q[:,None]**1.7; fl=fr*(.075+.045*math.sin(5.1*t+sd)+.030*np.sin(9.3*t+sd*2-q[:,None]*3+a*2)); si=q[:,None]**2*.018*np.sin(6.2*t+a*3+sd)
        return np.stack([C[:,None,0]+rx[:,None]*fold*np.cos(a)+fl,C[:,None,1]+ry[:,None]*fold*np.sin(a)+si,C[:,None,2]+q[:,None]**2*hem+.35*fl],-1).reshape(-1,3)
    def sash(t):
        w=np.linspace(-.5,.5,4); v=np.linspace(0,1,22); out=[]
        for k,(ln,y0) in enumerate(((.46,.12),(.34,.15))):
            x=C[0,0]+.10+v*ln*(.42+.18*math.sin(3.3*t+sd+k))+.035*v*np.sin(11*t-v*7+k+sd); z=C[0,2]-.02-ln*v*(.86-.10*math.sin(3.3*t+sd+k))+.02*v*np.sin(9*t-v*6+k); y=y0+.05*v*np.sin(7*t-v*5+sd+k); out.append(np.stack([x[:,None]+w*.02,y[:,None]+w*.055,z[:,None]+w*.012],-1).reshape(-1,3))
        return np.concatenate(out)
    me_['cloth']=[(obj(name+'_kilt',kilt(0),gridfaces(18,72,wrap=True),cloth,ship,attrs={'velocity':kilt(0)*0}),kilt),(obj(name+'_sash',sash(0),np.r_[gridfaces(22,4),gridfaces(22,4)+88],cloth,ship,attrs={'velocity':sash(0)*0}),sash)]
    b=[tube(np.stack([C[0,0]+.135*np.cos(a),.155*np.sin(a),C[0,2]-.01+0*a],-1)[np.r_[0:72,0]],.018,6)]; v,f,u,_=merge(b); obj(name+'_belt',W(v),f,cloth,ship)
    P=[]; el(hd+[-.022,0,.050],(.105,.086,.092)); el(hd+[-.085,0,-.035],(.045,.060,.085)); el(hd+[.044,0,-.112],(.040,.044,.046)); rr=np.random.default_rng(int(sd*10)+3)
    for k in range(26): h=rr.uniform(-1,1); st=hd+[-.075+.03*rr.random(),.075*h,rr.uniform(-.05,.05)]; ln=rr.uniform(.10,.20); P.append(limb(st,st+[-.02+ln*rr.uniform(-.25,.30),.03*h,-ln],.016,.005))
    v,f,u,_=merge(P); o=obj(name+'_hair',W(v),f,HAIR,ship); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.009; m.use_smooth_shade=True
HAIR=None; MEN=[]
def key(f,mo):
    """men keep their balance: they lean against the roll and pitch, shift weight and breathe"""
    i=max(int(f),0); t=(f-1)/FPS
    for m in MEN:
        s=m['seed']; p=m['piv']; j=max(i-6,0); p.rotation_euler=(-.75*mo['roll'][j]+.012*math.sin(.9*t+s),.70*mo['pitch'][j]+.014*math.sin(.7*t+s*2),p['face']+.05*math.sin(.45*t+s)); p.keyframe_insert('rotation_euler',frame=f)
def set(f):
    t=(f-1)/FPS
    for m in MEN:
        for o,fn in m['cloth']: v=fn(t); w=(fn(t+.02)-fn(t-.02))/.04; o.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); o.data.attributes['velocity'].data.foreach_set('vector',w.astype(np.float32).ravel()); o.data.update()
def build(ship,spar):
    global HAIR
    import hull
    HAIR=hull.plain('hair',(.010,.007,.005),(.03,.02,.014),9.); skin=hull.plain('skin',(.17,.085,.045),(.25,.13,.075),4.,rough=.55,dist=.003); cl=hull.plain('wool',(.20,.135,.08),(.34,.26,.17),6.)
    # helmsman on the raised stern deck, clear of the sail, one hand on the tiller, the other on the rail behind him
    human('helm',ship,(-6.22,.10,1.36),math.radians(8),dict(head=(.075,0,1.535),neck=(.02,0,1.385),chest=(.005,0,1.21),pelvis=(-.03,0,.90),shL=(.03,.185,1.345),elL=(.165,.27,1.10),haL=(.40,.23,1.055),shR=(-.02,-.185,1.325),elR=(.10,-.42,1.14),haR=(.24,-.56,.90),hpL=(-.02,.085,.86),knL=(.10,.12,.47),anL=(.13,.13,.07),hpR=(-.04,-.085,.86),knR=(-.07,-.12,.46),anR=(-.20,-.14,.07)),skin,cl)
    # lookout by the bow post, one arm up on the forestay
    human('lookout',ship,(5.98,-.05,1.32),math.radians(-6),dict(head=(-.02,.02,1.49),neck=(-.05,.01,1.345),chest=(-.045,0,1.17),pelvis=(-.02,.02,.865),shL=(-.09,.185,1.285),elL=(-.17,.29,1.01),haL=(-.06,.30,.77),shR=(.00,-.175,1.345),elR=(.21,-.17,1.50),haR=(.33,-.03,1.82),hpL=(-.02,.10,.83),knL=(-.10,.15,.45),anL=(-.25,.17,.07),hpR=(-.02,-.07,.83),knR=(.20,-.10,.50),anR=(.21,-.12,.07)),skin,cl)
    # a third man amidships, his back to us, leaning on the far fence
    human('hand',ship,(1.75,-1.62,.50),math.radians(-97),dict(head=(.20,.02,1.47),neck=(.12,0,1.345),chest=(.07,0,1.18),pelvis=(-.08,0,.89),shL=(.13,.185,1.30),elL=(.30,.27,1.09),haL=(.42,.08,1.12),shR=(.13,-.185,1.30),elR=(.29,-.28,1.09),haR=(.44,-.10,1.10),hpL=(-.08,.085,.86),knL=(.03,.10,.47),anL=(-.03,.11,.07),hpR=(-.08,-.085,.86),knR=(-.12,-.11,.46),anR=(-.24,-.12,.07)),skin,cl)
    for n_,x0,x1,zz in(('sterndeck',-6.75,-5.5,1.32),('foredeck',5.35,6.6,1.28)):
        us=np.linspace(x0,x1,12); yy=hull.section(us/hull.L,.86)[0]; w=np.linspace(-1,1,8); P=np.stack([np.broadcast_to(us[:,None],(12,8)),yy[:,None]*w[None],np.full((12,8),zz)],-1); obj(n_,P.reshape(-1,3),gridfaces(12,8),spar,ship,P.reshape(-1,3)[:,:2],attrs={'part':np.full(96,60.)})
    # quarter rudder on the camera side, on a stanchion, with its tiller
    parts=[tube([[-5.05,1.62,2.75],[-5.75,2.32,-1.35]],[.055,.065],10)]; 
    q=np.linspace(0,1,14); bl=np.array([-5.43,2.00,.55])+(np.array([-5.90,2.46,-2.1])-np.array([-5.43,2.00,.55]))*q[:,None]; parts.append(tube(bl,.05+.20*np.sin(np.pi*np.clip(q*.9+.06,0,1))**.7,10,flat=.28)); parts.append(tube([[-5.0,1.58,.9],[-5.10,1.66,2.35]],[.06,.05],8)); parts.append(tube([[-5.06,1.63,2.66],[-5.84,.22,2.30]],[.030,.020],8))
    v,f,u,p=merge(parts); obj('rudder',v,f,spar,ship,u,attrs={'part':p+40})

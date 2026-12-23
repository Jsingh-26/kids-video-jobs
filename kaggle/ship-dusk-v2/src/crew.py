"""Three small backlit figures that work the ship. Bodies are one smooth mesh each, bent every frame by a skeleton: planted feet, hands on real ropes, a back that keeps its balance."""
import numpy as np, math, bpy
from util import *; from cfg import *
def limb(a,b,r0,r1,mid=None,n=9):
    """a tapered, slightly full limb with round closed ends"""
    a,b=np.array(a,float),np.array(b,float); q=np.linspace(0,1,n)[:,None]; m=(a+b)/2 if mid is None else np.array(mid,float); P=(1-q)**2*a+2*q*(1-q)*(2*m-(a+b)/2)+q*q*b; r=np.interp(q[:,0],[0,1],[r0,r1])*(1+.12*np.sin(np.pi*q[:,0]))
    d0=P[0]-P[1]; d0/=np.linalg.norm(d0); d1=P[-1]-P[-2]; d1/=np.linalg.norm(d1); e=np.array([.35,.7,.92,.999]); c=np.sqrt(1-e*e)
    return tube(np.r_[(P[0]+d0*r[0]*e[:,None])[::-1],P,P[-1]+d1*r[-1]*e[:,None]],np.r_[(r[0]*c)[::-1],r,r[-1]*c],12)
def ball(c,r,sq=(1,1,1),n=12): th=np.linspace(.02,np.pi-.02,n); return tube(np.array(c)+np.c_[0*th,0*th,-np.cos(th)*r*sq[2]],np.sin(th)*r,12)

UA,FA,TH,SH=.285,.262,.415,.405      # upper arm, forearm, thigh, shin
def rot(ax,a):
    c,s_=math.cos(a),math.sin(a); return np.array({'x':[[1,0,0],[0,c,-s_],[0,s_,c]],'y':[[c,0,s_],[0,1,0],[-s_,0,c]],'z':[[c,-s_,0],[s_,c,0],[0,0,1]]}[ax],float)
def ease(t,K):
    """value at t through keys (time,value), with soft starts and stops"""
    T=[k[0] for k in K]; V=[np.asarray(k[1],float) for k in K]
    if t<=T[0]: return V[0]
    for a in range(len(T)-1):
        if t<=T[a+1]: u=(t-T[a])/(T[a+1]-T[a]); u=u*u*u*(u*(6*u-15)+10); return V[a]*(1-u)+V[a+1]*u
    return V[-1]
def drift(t,s,a=1.): return a*(.6*math.sin(.83*t+s)+.3*math.sin(1.9*t+2.3*s)+.15*math.sin(3.1*t+4.1*s))
def reach(a,b,l1,l2,pole):
    """two-bone reach from a to b, bending toward pole; pulls b in when it is out of reach"""
    d=b-a; n=np.linalg.norm(d); m=min(n,(l1+l2)*.992); d=d/n; b=a+d*m; x=(l1*l1-l2*l2+m*m)/(2*m); h=math.sqrt(max(l1*l1-x*x,0)); p=np.asarray(pole,float); p=p-d*(p@d); p/=np.linalg.norm(p); return a+d*x+p*h,b
def skeleton(pv,hipyaw,lean,side,twist,hyaw,hpitch,ank,hands,poles,knee,crouch=0.):
    """joints from a few meanings. lean = forward, side = to his left, all in radians"""
    Rp=rot('z',hipyaw)@rot('y',lean*.3)@rot('x',-side*.3); Rc=rot('z',hipyaw+twist)@rot('y',lean)@rot('x',-side); J={'Rp':Rp,'Rc':Rc}; pv=np.asarray(pv,float); J['pv']=pv; J['ch']=pv+.5*(Rp+Rc)@[0,0,.30]; J['nk']=J['ch']+Rc@[.015,0,.185]
    Rh=rot('z',hipyaw+twist+hyaw)@rot('y',lean*.35+hpitch); J['Rh']=Rh; J['hd']=J['nk']+Rh@[.045,0,.145]
    for s,y in(('L',1),('R',-1)):
        shp=J['ch']+Rc@[-.005,y*.185,.125]; h=np.asarray(hands[s],float); up=np.clip((h[2]-shp[2])/.45,0,1); shp=shp+Rc@[0,-.02*y*up,.045*up]; J['sh'+s]=shp; J['el'+s],J['ha'+s]=reach(shp,h,UA,FA,Rc@np.asarray(poles[s],float)); hp=pv+Rp@[0,y*.088,-.035]; J['hp'+s]=hp; J['kn'+s],J['an'+s]=reach(hp,np.asarray(ank[s],float),TH,SH,Rp@np.asarray(knee[s],float))
    return J
REST=skeleton((0,0,.885),0,0,0,0,0,0,{'L':(-.01,.17,.075),'R':(-.01,-.17,.075)},{'L':(.05,.58,1.00),'R':(.05,-.58,1.00)},{'L':(-1,.1,0),'R':(-1,-.1,0)},{'L':(1,.1,0),'R':(1,-.1,0)})
def align(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c+1e-9)
SEG=[('hd',None),('ch','nk'),('pv','ch')]+[(a+s,b and b+s) for s in 'LR' for a,b in(('sh','el'),('el','ha'),('ha',None),('hp','kn'),('kn','an'),('an',None))]
def bones(J):
    """rotation and origin of every bone: torso and head carry a full turn, limbs swing from their rest direction"""
    out=[]
    for a,b in SEG:
        if a=='hd': R=J['Rh']
        elif a=='ch': R=J['Rc']
        elif a=='pv': R=J['Rp']
        elif a[:2]=='ha': R=align(REST[a]-REST['el'+a[2]],J[a]-J['el'+a[2]])
        elif a[:2]=='an': R=rot('z',math.atan2(J['Rp'][1,0],J['Rp'][0,0]))
        else: R=align(REST[b]-REST[a],J[b]-J[a])
        out.append((R,J[a]-R@REST[a]))
    return np.stack([o[0] for o in out]),np.stack([o[1] for o in out])
def weights(V):
    D=[]
    ext={'hd':np.array([.03,0,.02]),'haL':(REST['haL']-REST['elL'])*.35,'haR':(REST['haR']-REST['elR'])*.35,'anL':np.array([.15,0,-.04]),'anR':np.array([.15,0,-.04])}; rad={'hd':.09,'ch':.13,'pv':.12,'sh':.05,'el':.04,'ha':.03,'hp':.075,'kn':.045,'an':.03}
    for a,b in SEG: p=REST[a]; q=REST[b] if b else p+ext[a]; d=q-p; u=np.clip(((V-p)@d)/(d@d),0,1); D.append(np.linalg.norm(V-p-u[:,None]*d,axis=1)-rad[a[:2]])
    D=np.array(D).T; W=np.exp(-(D-D.min(1,keepdims=True))/.022); return W/W.sum(1,keepdims=True)
def baked(name,parts,m_,ship,voxel,uvless=True):
    v,f,u,_=merge(parts); o=obj(name+'_t',v,f,None,None,u); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=voxel; m.use_smooth_shade=True; m2=o.modifiers.new('s','SMOOTH'); m2.factor=.5; m2.iterations=5
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e); bpy.data.objects.remove(o); V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); me.materials.clear(); me.materials.append(m_); me.attributes.new('velocity','FLOAT_VECTOR','POINT'); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.parent=ship; return o,V.astype(float)
def human(name,ship,at,face,pose,skin,cloth,build_=1.):
    """a lean man 1.66 m tall. pose(t) gives his joints in his own frame (x forward, y left, z up from the soles); at = feet, face = turn about z"""
    piv=bpy.data.objects.new(name+'_feet',None); bpy.context.scene.collection.objects.link(piv); piv.parent=ship; piv.location=at; piv.rotation_euler=(0,0,face); sd=len(MEN)*2.1; me_={'pose':pose,'skin':[],'cloth':[]}; MEN.append(me_)
    P=[]; el=lambda c,r:P.append((lambda t:(np.asarray(t[0])*np.array(r)+np.asarray(c),t[1],t[2]))(ball((0,0,0),1.,n=16))); g=lambda k:REST[k]; hd,nk,ch,pv=g('hd'),g('nk'),g('ch'),g('pv'); B=build_
    el(hd+[-.012,0,.03],(.098,.076,.095)); el(hd+[.030,0,-.045],(.060,.052,.070)); el(hd+[.092,0,-.012],(.018,.012,.022)); el(hd+[.052,0,-.100],(.045,.042,.055))
    P.append(limb(hd-[.02,0,.06],nk,.050,.060)); el(ch+[0,0,.02],(.112*B,.152*B,.150)); el(ch+[-.005,0,.10],(.080*B,.178*B,.062)); el(ch+[-.03,0,.13],(.06,.12,.055)); P.append(limb(ch+[0,0,-.03],pv,.112*B,.112*B)); el(pv,(.115,.150,.105))
    for s in 'LR':
        sh,eb,ha,hp,kn,an=(g(k+s) for k in('sh','el','ha','hp','kn','an')); P.append(limb(nk-[0,0,.03],sh,.055,.062)); el(sh,(.066*B,.066*B,.070)); d=(ha-eb)/np.linalg.norm(ha-eb); P+=[limb(sh,eb,.060*B,.043,(sh+eb)/2+[0,0,.004]),limb(eb,ha,.050*B,.028,eb*.7+ha*.3),limb(ha,ha+d*.07,.030,.036)]; el(ha+d*.075,(.040,.034,.042))
        P+=[limb(hp,kn,.088,.054),limb(kn,an,.060,.036,(kn+an)/2+[-.022,0,.05]),limb(an+[-.04,0,-.04],an+[.17,0,-.055],.036,.026)]
    o,V=baked(name,P,skin,piv,.011); me_['skin'].append((o,V,weights(V)))
    P=[]; el(hd+[-.022,0,.050],(.108,.088,.092)); el(hd+[-.080,0,-.035],(.050,.066,.090)); el(hd+[.050,0,-.118],(.044,.046,.055)); rr=np.random.default_rng(int(sd*10)+3)
    for k in range(34): h=rr.uniform(-1,1); st=hd+[-.075+.03*rr.random(),.075*h,rr.uniform(-.05,.05)]; ln=rr.uniform(.10,.20); P.append(limb(st,st+[-.02+ln*rr.uniform(-.25,.30),.03*h,-ln],.016,.005))
    o,V=baked(name+'_hair',P,HAIR,piv,.009); w=np.zeros((len(V),len(SEG))); a=np.clip((hd[2]-.05-V[:,2])/.16,0,1)*.35*(V[:,0]<hd[0]); w[:,0]=1-a; w[:,1]=a; me_['skin'].append((o,V,w))
    a=np.linspace(0,2*np.pi,72,endpoint=False); q=np.linspace(0,1,18)
    def kilt(t,J):   # the wind comes from behind: the front edge lifts and snaps, the back presses on the legs
        up=J['Rp']@[0,0,.10]; wa=J['pv']+up; lo=(J['knL']+J['knR'])/2+[0,0,.10]; C=wa+(lo-wa)*q[:,None]; sp=abs(J['knL'][0]-J['knR'][0])/2; sy=abs(J['knL'][1]-J['knR'][1])/2; rx=np.interp(q,[0,.25,1],[.122,.135,.120+sp]); ry=np.interp(q,[0,.25,1],[.140,.162,.085+max(sy,.07)])
        fold=1+(.012+.050*q[:,None])*np.sin(a*9+q[:,None]*1.6)+.03*q[:,None]*np.sin(a*17+2); hem=.035*np.sin(a*2+1)+.012*np.sin(a*9); fr=np.clip(np.cos(a-.35),0,1)**2*q[:,None]**1.7; fl=fr*(.065+.045*math.sin(5.1*t+sd)+.030*np.sin(9.3*t+sd*2-q[:,None]*3+a*2)); si=q[:,None]**2*.022*np.sin(6.2*t+a*3+sd)
        return np.stack([C[:,None,0]+rx[:,None]*fold*np.cos(a)+fl,C[:,None,1]+ry[:,None]*fold*np.sin(a)+si,C[:,None,2]+q[:,None]**2*hem+.35*fl],-1).reshape(-1,3)
    def sash(t,J):
        w=np.linspace(-.5,.5,4); v=np.linspace(0,1,22); out=[]; W=J['pv']+J['Rp']@[0,0,.10]
        for k,(ln,y0) in enumerate(((.46,.12),(.34,.15))):
            x=W[0]+.10+v*ln*(.42+.18*math.sin(3.3*t+sd+k))+.035*v*np.sin(11*t-v*7+k+sd); z=W[2]-.02-ln*v*(.86-.10*math.sin(3.3*t+sd+k))+.02*v*np.sin(9*t-v*6+k); y=W[1]+y0+.05*v*np.sin(7*t-v*5+sd+k); out.append(np.stack([x[:,None]+w*.02,y[:,None]+w*.055,z[:,None]+w*.012],-1).reshape(-1,3))
        return np.concatenate(out)
    ring=np.stack([.135*np.cos(a),.155*np.sin(a),.09+0*a],-1)[np.r_[0:72,0]]; belt=lambda t,J:tube(J['pv']+ring@J['Rp'].T,.018,6)[0]
    J0=pose(0.)
    for n_,fn,F in(('_kilt',kilt,gridfaces(18,72,wrap=True)),('_sash',sash,np.r_[gridfaces(22,4),gridfaces(22,4)+88]),('_belt',belt,gridfaces(73,6,wrap=True))): v=fn(0.,J0); me_['cloth'].append((obj(name+n_,v,F,cloth,piv,attrs={'velocity':v*0}),fn))
    return piv
HAIR=None; MEN=[]; EXTRA=[]
def put(o,v0,v1,v): o.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); o.data.attributes['velocity'].data.foreach_set('vector',((v1-v0)/.04).astype(np.float32).ravel()); o.data.update()
def set(f):
    t=(f-1)/FPS; T=(t-.02,t+.02,t)
    for m in MEN:
        JJ=[m['pose'](x) for x in T]; BB=[bones(J) for J in JJ]
        for o,V,W in m['skin']: put(o,*[np.einsum('vb,bij,vj->vi',W,R,V,optimize=True)+W@p for R,p in BB])
        for o,fn in m['cloth']: put(o,*[fn(x,J) for x,J in zip(T,JJ)])
    for o,fn in EXTRA: put(o,*[fn(x) for x in T])
class Act:
    """what each man does over the eight seconds. at/face place him; balance() is how upright leans against a moving deck"""
    def __init__(s,mo): s.mo=mo
    def tilt(s,t,face,k=.75):     # true vertical seen from the deck, in his own frame, felt a little late
        i=np.clip(t*FPS+1-4,1,len(s.mo['roll'])-2); g=lambda a:float(np.interp(i,np.arange(len(a)),a)); v=np.array([g(s.mo['pitch'])*k,g(s.mo['roll'])*k,1.]); return rot('z',-face)@v
    def loc(s,p,at,face): return rot('z',-face)@(np.asarray(p,float)-at)

def stay(q): a=np.array([.33,0,8.50]); b=np.array([7.46,0,2.35]); return a+(b-a)*q-np.array([0,0,.12*4*q*(1-q)])
TA,TB=np.array([-5.05,1.62,2.75]),np.array([-5.75,2.32,-1.35]); TD=(TB-TA)/np.linalg.norm(TB-TA)
def helm_angle(t): return ease(t,[(-1,.02),(.9,.02),(2.5,.17),(3.5,.13),(5.3,-.09),(6.5,-.05),(8.5,.08)])+.010*math.sin(2.3*t)
def turn(P,t):      # the oar turns on its own length when the tiller moves
    a=helm_angle(t); P=np.asarray(P,float); d=P-TA; return TA+d*math.cos(a)+np.cross(TD,d)*math.sin(a)+TD*(d@TD)[...,None]*(1-math.cos(a))
GRIP=np.array([-5.80,.30,2.325])
def sheet_hand(t): return np.array([-5.98,-.50,2.30])+np.array([-.16,.02,.05])*ease(t,[(0,0),(2.7,0),(3.5,1),(4.1,.35),(4.9,1.15),(6.6,1.),(8,.7)])+.012*math.sin(2.9*t)
def poses(mo):
    A=Act(mo); out={}
    at1,f1=np.array([-6.22,.10,1.36]),math.radians(8)
    def helm(t):      # leans his weight into the tiller, eases it back, hauls the sheet twice
        u=A.tilt(t,f1); g=A.loc(turn(GRIP,t),at1,f1); h=A.loc(sheet_hand(t),at1,f1); push=g[0]-.42; hl=ease(t,[(0,0),(2.7,0),(3.5,1),(4.1,.35),(4.9,1.15),(6.6,1.),(8,.7)])
        return skeleton([-.03+u[0]*.86+.30*push-.05*hl+.008*drift(t,1),u[1]*.86-.02*hl+.012*drift(t,2),.875-.02*hl],.0-.10*hl,.05+u[0]+.55*push-.16*hl+.012*drift(t,3),-(-u[1])+.02*drift(t,4),-.30*hl+.5*push,ease(t,[(0,.0),(1.4,.05),(2.6,.35),(3.7,.45),(5.4,-.10),(6.6,.0),(7.6,.25)])+.03*drift(t,5),ease(t,[(0,-.05),(2.9,-.12),(3.7,-.16),(5.0,-.18),(5.9,.0),(8,-.06)]),{'L':(.13,.14,.07),'R':(-.22,-.15,.07)},{'L':g-[.06,-.02,.02],'R':h},{'L':(-.35,.6,-.8),'R':(-.5,-.7,-.5)},{'L':(1,.15,0),'R':(1,-.2,0)})
    at2,f2=np.array([6.15,.20,1.34]),math.radians(-42)
    def look(t):      # shifts his grip, leans out, leans out to look ahead, a hand at his belt, turns to the helm, eases back
        u=A.tilt(t,f2); q=ease(t,[(0,.848),(.5,.848),(1.2,.866),(5.4,.866),(6.2,.852)]); lift=math.exp(-((t-.85)/.17)**2)+math.exp(-((t-5.8)/.18)**2); h=A.loc(stay(q),at2,f2)+[-.030,.0,-.072-.05*lift]; out_=ease(t,[(0,0),(.6,0),(1.8,1),(4.9,.85),(6.3,.1),(8,.25)])
        pv=[-.02+u[0]*.84+.075*out_+.008*drift(t,7),.02+u[1]*.84+.03*out_+.012*drift(t,8),.862-.018*out_]; ln=.02+u[0]+.13*out_+.012*drift(t,9); hy=ease(t,[(0,.55),(1.0,.25),(2.0,-.05),(3.0,.05),(3.7,1.25),(4.5,1.2),(5.3,.0),(6.6,-.05),(7.6,.35),(8,.4)]); tw=.10-.12*out_+ease(t,[(2.9,0),(3.7,.28),(4.5,.25),(5.3,0)])
        J=skeleton(pv,.02,ln,u[1]+.02*drift(t,1.5),tw,hy,ease(t,[(0,0),(1.8,-.06),(4.5,-.02),(6.5,.10),(8,.04)]),{'L':(-.24,.17,.07),'R':(.20,-.12,.07)},{'L':(0,.4,1),'R':h},{'L':(-1,.4,-.4),'R':(-.3,-1,-.5)},{'L':(1,.25,0),'R':(1,-.15,0)})
        rest=np.array([.02+.025*math.sin(1.9*t),.27,.80])+[pv[0],pv[1],0]; low=np.array([.19,.10,1.00])+[pv[0],pv[1],0]; k=float(ease(t,[(0,0),(1.5,0),(2.4,1),(5.0,1),(5.9,0),(8,0)])); hl=rest*(1-k)+low*k+math.sin(math.pi*k)*np.array([-.03,.10,-.02])
        J['elL'],J['haL']=reach(J['shL'],hl,UA,FA,J['Rc']@np.array([-.9+.5*k,.7,-.5-.3*k])); return J
    at3,f3=np.array([1.75,-1.50,.52]),math.radians(-75)
    def hand(t):      # coils down a line: the right arm swings wide, brings the bight back to the left hand
        u=A.tilt(t,f3); w=2*math.pi*(t/1.55)+.3; s_=.5-.5*math.cos(w+.35*math.sin(w)); c=math.sin(w)
        pv=[-.02+u[0]*.88+.01*c,u[1]*.88-.03*s_,.885]; J=skeleton(pv,-.05-.10*s_,.10+u[0]+.05*(1-s_),u[1]-.05*s_,-.32*s_+.05,ease(t,[(0,.1),(2.4,.0),(3.2,.55),(5.0,.6),(5.8,.0),(8,-.1)]),.30-.18*s_+ease(t,[(2.4,0),(3.2,-.25),(5,-.25),(5.8,0)]),{'L':(.05,.15,.07),'R':(-.08,-.15,.07)},{'L':(0,.4,1),'R':(0,-.4,1)},{'L':(-.5,.8,-.6),'R':(-.4,-.8,-.4)},{'L':(1,.15,0),'R':(1,-.15,0)})
        l=np.array([.33,.13,1.16])+[pv[0],pv[1],.02*c]; r_=np.array([.36,.02,1.18])*(1-s_)+np.array([.12,-.62,1.20])*s_+np.array([.10,0,.09])*c*(1 if c>0 else .5)*.8+[pv[0],pv[1],0]
        for s,h in(('L',l),('R',r_)): J['el'+s],J['ha'+s]=reach(J['sh'+s],h,UA,FA,J['Rc']@np.array([-.4,.8 if s=='L' else -.7,-.6]))
        return J
    out.update(helm=(at1,f1,helm),lookout=(at2,f2,look),hand=(at3,f3,hand)); return out
def build(ship,spar,mo):
    global HAIR
    import hull
    HAIR=hull.plain('hair',(.010,.007,.005),(.03,.02,.014),9.); skin=hull.plain('skin',(.17,.085,.045),(.25,.13,.075),4.,rough=.55,dist=.003); cl=hull.plain('wool',(.20,.135,.08),(.34,.26,.17),6.); rope=hull.plain('coil',(.10,.065,.035),(.24,.17,.10),20.)
    S_=poses(mo); 
    for n_,(at,fc,p) in S_.items(): piv=human(n_,ship,at,fc,p,skin,cl,{'helm':1.06,'lookout':1.,'hand':1.1}[n_])
    ps=S_['hand'][2]; th=np.linspace(0,2*np.pi*4,90)
    def coil(t):      # the coil in his left hand and the line running to his right
        J=ps(t); L=J['haL']+[.05,0,-.03]; R_=J['haR']+(J['haR']-J['elR'])*.28; c=L+np.stack([.03*np.sin(th*.23),.095*np.sin(th)*(1+.06*np.sin(th*.7)),-.17+.17*np.cos(th)+.012*np.sin(th*1.3)],-1); q=np.linspace(0,1,30)[:,None]; d=np.linalg.norm(R_-L); br=L+(R_-L)*q-np.array([0,0,1.])*(4*q*(1-q))*max(.05,.42*(1-d/.95)); z=R_[2]; fl=np.array([-.05,-.34,0]); tl=R_*(1-q)+np.array([R_[0]*.4+.05,R_[1]*.5-.2,-.15])*q+np.array([.05,-.06,0])*np.sin(q*4+2.*t)*q
        return np.concatenate([tube(x,.011,6)[0] for x in(c,br,tl)])
    v=coil(0.); F=np.concatenate([gridfaces(n,6,wrap=True)+o for n,o in((90,0),(30,540),(30,720))]); EXTRA.append((obj('coil',v,F,rope,piv,attrs={'velocity':v*0}),coil))
    for n_,x0,x1,zz in(('sterndeck',-6.75,-5.5,1.32),('foredeck',5.35,6.6,1.28)):
        us=np.linspace(x0,x1,12); yy=hull.section(us/hull.L,.86)[0]; w=np.linspace(-1,1,8); P=np.stack([np.broadcast_to(us[:,None],(12,8)),yy[:,None]*w[None],np.full((12,8),zz)],-1); obj(n_,P.reshape(-1,3),gridfaces(12,8),spar,ship,P.reshape(-1,3)[:,:2],attrs={'part':np.full(96,60.)})
    # quarter rudder on the camera side, on a stanchion, with its tiller
    parts=[tube([[-5.05,1.62,2.75],[-5.75,2.32,-1.35]],[.055,.065],10)]; 
    q=np.linspace(0,1,14); bl=np.array([-5.43,2.00,.55])+(np.array([-5.90,2.46,-2.1])-np.array([-5.43,2.00,.55]))*q[:,None]; parts.append(tube(bl,.05+.20*np.sin(np.pi*np.clip(q*.9+.06,0,1))**.7,10,flat=.28)); parts.append(tube([[-5.0,1.58,.9],[-5.10,1.66,2.35]],[.06,.05],8)); parts.append(tube([[-5.06,1.63,2.66],[-5.84,.22,2.30]],[.030,.020],8))
    PP=[parts[0],parts[1],parts[3]]; v,f,u,p=merge(PP); EXTRA.append((obj('rudder',v,f,spar,ship,u,attrs={'part':p+40,'velocity':v*0}),lambda t,v=v:turn(v,t))); v,f,u=parts[2]; obj('stanchion',v,f,spar,ship,u,attrs={'part':v[:,0]*0+42})

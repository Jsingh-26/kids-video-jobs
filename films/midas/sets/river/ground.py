"""Terrain fan, rocks, and the materials of earth, stone, sand and gold."""
import numpy as np, math, bpy, bmesh
from util import *
def fan(hf,mat,cam,yaw=0.,fov=60.,r0=.8,R=9000.,h=1.,na=900,k=.0010,kmax=.008,attrs=None,name='ground'):
    """height field seen from the camera: dense where the lens looks closely. hf(x,y)->z; yaw is degrees right of +y"""
    r=[r0]
    while r[-1]<R: r.append(r[-1]+max(min(k*r[-1]**2/h,kmax*r[-1]),.0015*r[-1]))
    r=np.array(r); a=np.radians(np.linspace(yaw-fov/2,yaw+fov/2,na)); A,Rr=np.meshgrid(a,r,indexing='ij'); x=cam[0]+Rr*np.sin(A); y=cam[1]+Rr*np.cos(A); z=hf(x,y); at={n:f(x,y,z).ravel() for n,f in (attrs or {}).items()}; print(name,x.shape,flush=True); return obj(name,np.stack([x,y,z],-1).reshape(-1,3),gridfaces(na,len(r),flip=True),mat,attrs=at)
_ico={}
def ico(sub):
    if sub not in _ico: b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1.); _ico[sub]=(np.array([v.co for v in b.verts]),np.array([[v.index for v in f.verts] for f in b.faces])); b.free()
    return _ico[sub]
def rock(seed,mat,sub=5,shape=(1,.8,.65),cuts=13,rough=1.,name='rock',link=False,loc=None,size=1.,yaw=0.,blocky=0.,k=16.,tilt=0.):
    """broken stone: planes cut from a ball, edges worn, then weathering at several scales"""
    r=np.random.default_rng(seed); d,F=ico(sub); N=r.normal(size=(cuts,3)); N/=np.linalg.norm(N,axis=1)[:,None]; h=r.uniform(.58,.95,cuts); 
    if blocky:   # bedding planes and two sets of joints, as in limestone
        J=np.array([[0,0,1],[0,0,-1],[1,.15,0],[-1,-.1,0],[.1,-1,.08],[-.1,1,0]]*2,float)+r.normal(0,blocky,(12,3)); J/=np.linalg.norm(J,axis=1)[:,None]; N=np.r_[J,N[:4]]; h=np.r_[r.uniform(.60,.80,12),h[:4]]
    c=d@N.T; q=np.where(c>.05,h/np.maximum(c,.05),9.); q=np.c_[q,np.full(len(d),1.05)]; rad=-np.log(np.exp(-k*q).sum(1))/k; p=d*rad[:,None]
    x,y,z=p.T; w=rough; rad=rad+w*(.10*fbm(x*1.3,y*1.3,z*1.3,3,seed=seed)+.055*fbm(x*4,y*4,z*6,4,.55,seed=seed+9)-.05*np.clip(fbm(x*2.4,y*2.4,z*2.4,4,seed=seed+20,ridge=True)-1.05,0,1)); p=d*rad[:,None]*np.asarray(shape); a=yaw; M=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); p=p@M.T; a=r.normal(0,1,2)*tilt; p=p@np.array([[1,0,0],[0,math.cos(a[0]),-math.sin(a[0])],[0,math.sin(a[0]),math.cos(a[0])]])@np.array([[math.cos(a[1]),0,math.sin(a[1])],[0,1,0],[-math.sin(a[1]),0,math.cos(a[1])]]); p=p*size; p=p+np.asarray(loc) if loc is not None else p; return obj(f'{name}{seed}',p,F,mat,link=link)
def pebble(seed,mat,sub=3):
    r=np.random.default_rng(seed); d,F=ico(sub); s=np.array([1,r.uniform(.62,.95),r.uniform(.38,.75)]); e=r.uniform(.75,1.0); p=np.sign(d)*np.abs(d)**e; p*=(1+.10*fbm(*(d*1.2).T,2,seed=seed)+.02*fbm(*(d*5).T,2,seed=seed+3))[:,None]; return obj(f'peb{seed}',p*s*.5,F,mat,link=False)
# ---------- materials
def limestone(name='lime',moss=0.,wz=None,lichen=1.,base=((.33,.30,.25),(.55,.51,.43)),S=1.,wetk=.38,wetpt=None):
    """grey-cream limestone. moss 0..1 grows on tops; wz = water level: a dark wet band and algae sit just above it"""
    t=mat(name); P=t.pos(); X,Y,Z=t.sep(P); o=t.n('VectorMath',{0:P,1:t.scale(t.noise(P,1.3*S,3,.5,out=1),.25)},operation='ADD'); a=t.noise(o,1.1*S,10,.62); b=t.noise(P,9*S,8,.68); c=t.noise(P,60*S,5,.65); up=t.up(); nb=t.n('Bump',{'Height':a,'Distance':.05/S,'Strength':.5})
    col=t.mix(t.map(a,.32,.68),*base); col=t.mix(t.map(b,.50,.72,0,.65),col,(.20,.165,.12)); col=t.mix(t.map(b,.46,.30,0,.45),col,(.66,.61,.51)); col=t.mix(t.mul(t.map(c,.40,.62),.35),col,(.14,.12,.10)); rs=t.noise(t.xyz(t.mul(X,3.*S),t.mul(Y,3.*S),t.mul(Z,.5*S)),1.4,5,.6); col=t.mix(t.map(rs,.52,.70,0,.55),col,(.13,.115,.09)); col=t.mix(t.map(t.noise(t.vm('ADD',P,(5,9,2)),.55*S,5,.6),.50,.66,0,.45),col,(.36,.24,.12)); col=t.mix(t.map(up,-.1,-.8,0,.5),col,(.16,.13,.095))
    li=t.vor(o,7.*S); l2=t.noise(P,16*S,6,.7); L=t.mul(t.map(t.add(li,t.mul(t.sub(l2,.5),.8)),.34,.22),t.map(t.noise(P,.9*S,2,.5),.50,.58)); col=t.mix(t.mul(L,.75*lichen),col,(.60,.58,.47)); L2=t.mul(t.map(t.add(t.vor(t.vm('ADD',o,(3.1,7.7,1.3)),5*S),t.mul(t.sub(l2,.5),.9)),.30,.18),t.map(t.noise(P,.7*S,2),.53,.60)); col=t.mix(t.mul(L2,.85*lichen),col,(.50,.25,.045))
    pit=t.vor(P,34*S); cr=t.vor(o,2.3*S,'DISTANCE_TO_EDGE'); ck=t.mul(t.map(cr,.0,.014,1,0),t.map(t.noise(P,2.2*S,3),.52,.66)); col=t.mix(t.mul(ck,.55),col,(.05,.042,.033)); hgt=t.add(t.add(t.mul(b,.5),t.mul(c,.10)),t.add(t.mul(t.map(pit,0,.45),.12),t.mul(ck,-.5))); n1=t.bump(t.add(hgt,t.mul(t.noise(o,4.*S,10,.72,.3),1.3)),.040/S,1.); ro=.86; 
    if moss>0:
        m=t.add(t.add(t.mul(up,.75),t.mul(t.sub(a,.5),1.7)),t.mul(t.sub(b,.5),.9)); m=t.map(m,1.02-moss,1.24-moss); f=t.noise(P,190*S,3,.7); mc=t.mix(t.map(t.noise(P,6*S,5),.35,.65),(.030,.052,.008),(.105,.150,.022)); mc=t.mix(t.map(f,.35,.7),t.mix(.75,mc,(0,0,0)),mc); col=t.mix(m,col,mc); n1=t.n('Bump',{'Height':t.add(t.mul(f,.35),t.mul(t.noise(P,28*S,4),.8)),'Distance':.02/S,'Strength':t.mul(m,1.),'Normal':n1})
    if wz is not None:
        w=t.map(t.add(Z,t.mul(t.sub(t.noise(P,3.5,4),.5),.09)),wz+.10,wz+.03)
        if wetpt: q=t.add(t.m2('ABSOLUTE',t.sub(X,wetpt[0])),t.mul(t.sub(t.noise(P,2.6,5),.5),1.1)); w=t.m2('MAXIMUM',w,t.mul(t.map(q,.85,.45),t.map(Z,wetpt[1]+.95,wetpt[1]+.55)))
        col=t.mix(w,col,t.mix(1.,col,(wetk,wetk*.95,wetk*.82),'MULTIPLY')); ro=t.map(w,0,1,.86,.13)
        return t.end(t.n('BsdfPrincipled',{'Base Color':col,'Roughness':ro,'Normal':n1,'Coat Weight':t.mul(w,.6),'Coat Roughness':.06}))
    return t.end(t.n('BsdfPrincipled',{'Base Color':col,'Roughness':ro,'Normal':n1}))
def pebmat(wz=0.,dust=0.,name='peb',S=1.,wetk=.42,under=False):
    t=mat(name); P=t.pos(); o=t.obj(); Z=t.sep(P)[2]; r=t.rnd(); w=t.white_(r) if False else t.n('TexWhiteNoise',{'W':r},out=0,noise_dimensions='1D'); rr=t.n('ValToRGB',{0:r},out=None); e=rr.color_ramp; e.interpolation='CONSTANT'; cs=[(.42,.37,.30),(.60,.56,.49),(.20,.19,.18),(.34,.25,.18),(.52,.44,.33),(.70,.67,.62),(.28,.27,.27),(.38,.21,.14),(.47,.45,.41),(.25,.24,.20)]; e.elements[0].position=0; e.elements[0].color=(*cs[0],1); e.elements[1].position=1/len(cs); e.elements[1].color=(*cs[1],1)
    for i in range(2,len(cs)): x=e.elements.new(i/len(cs)); x.color=(*cs[i],1)
    ov=t.vm('ADD',o,t.xyz(t.mul(r,91.),t.mul(r,37.),0)); a=t.noise(ov,2.2,8,.65); b=t.noise(ov,14.,5,.7); col=t.mix(1.,rr.outputs[0],t.mix(t.map(a,.3,.7),(.62,.60,.57),(1.28,1.25,1.2)),'MULTIPLY'); vein=t.map(t.m2('ABSOLUTE',t.sub(t.noise(ov,1.6,4,.55,.6),.5)),.0,.018,1,0); col=t.mix(t.mul(vein,t.map(w,.55,.6,0,.7)),col,(.72,.69,.62)); col=t.mix(t.map(b,.55,.75,0,.5),col,(.10,.085,.07)); up=t.up(); col=t.mix(t.mul(t.map(t.add(up,t.mul(t.sub(b,.5),1.)),.2,.9),dust),col,(.34,.26,.17))
    wt=t.map(t.add(Z,t.mul(t.sub(t.noise(P,9.,3),.5),.03)),wz+.035,wz+.008); col=t.mix(wt,col,t.mix(1.,col,(wetk,wetk*.94,wetk*.84),'MULTIPLY')); return t.end(t.n('BsdfPrincipled',{'Base Color':col,'Roughness':t.map(wt,0,1,.78,.12) if not under else t.map(Z,.004,-.004,.13,.50),'Specular IOR Level':.5 if not under else t.map(Z,.004,-.004,.5,.12),'Normal':t.bump(t.add(t.mul(a,.4),t.mul(b,.2)),.002/S,.7) if not under else t.bump(t.add(t.add(t.mul(a,.8),t.mul(b,.5)),t.mul(t.noise(ov,45.,4,.7),.25)),.0022,.9)}))
def earthmat(wz=0.,name='earth',far=False,sand=None,grass=((.105,.115,.030),(.27,.215,.085))):
    """banks and hills. attributes: bare (trodden earth), wet, gravel, scrub"""
    t=mat(name); P=t.pos(); Z=t.sep(P)[2]; bare=t.attr('bare'); wet=t.attr('wet'); gr=t.attr('gravel'); rk=t.attr('rocky'); n0=t.noise(P,.035,5,.55); n1=t.noise(P,.6,8,.62); n2=t.noise(P,7,8,.66); n3=t.noise(P,60,6,.7); n4=t.noise(P,420,3,.6)
    e=t.mix(t.map(n1,.33,.67),(.235,.165,.100),(.395,.295,.185)); e=t.mix(t.map(n2,.45,.7,0,.6),e,(.47,.375,.25)); e=t.mix(t.map(n3,.52,.68,0,.55),e,(.14,.095,.06)); e=t.mix(t.map(n4,.55,.7,0,.5),e,(.52,.44,.33))
    g=t.mix(t.map(t.add(t.mul(n0,.5),t.mul(n1,.5)),.38,.60),*grass); g=t.mix(t.map(n2,.45,.7,0,.6),g,t.mix(.6,g,(.02,.018,.008))); g=t.mix(t.map(n3,.5,.7,0,.35),g,(.36,.29,.14))
    v=t.vor(P,26.); gv=t.mix(t.map(t.vor(P,26.,out=1) if False else n3,.35,.65),(.26,.225,.18),(.47,.43,.36)); gv=t.mix(t.map(v,.25,.6,0,.75),gv,(.09,.07,.05)); rc=t.mix(t.map(t.noise(P,.25,10,.7),.35,.65),(.20,.175,.12),(.40,.355,.27))
    c=t.mix(bare,g,e); c=t.mix(gr,c,gv); c=t.mix(rk,c,rc); w=t.map(t.add(t.add(wet,t.mul(t.sub(n2,.5),.35)),t.mul(t.sub(n1,.5),.4)),.35,.65); c=t.mix(w,c,t.mix(1.,c,(.36,.33,.29),'MULTIPLY'))
    ck=t.vor(t.vm('ADD',P,t.scale(t.noise(P,4,3,out=1),.18)),6.5,'DISTANCE_TO_EDGE'); ck=t.mul(t.mul(t.map(ck,.0,.03,1,0),t.map(n1,.50,.62)),bare); c=t.mix(t.mul(ck,.6),c,(.07,.05,.032)); h=t.add(t.add(t.mul(n2,1.),t.mul(n3,.28)),t.add(t.mul(n4,.05),t.mul(ck,-.35))); bp=t.n('Bump',{'Height':h,'Distance':.022,'Strength':.8}); far_=t.n('CameraData',out=2); bp2=t.n('Bump',{'Height':t.add(t.mul(t.noise(P,.05,8,.65),30.),t.mul(n1,1.2)),'Distance':1.,'Strength':t.map(far_,60,600,0,.55),'Normal':bp})
    return t.end(t.n('BsdfPrincipled',{'Base Color':c,'Roughness':t.map(w,0,1,.95,.33 if name!='clod' else .7),'Specular IOR Level':t.map(w,0,1,.18,.6 if name!='clod' else .25),'Normal':bp2 if far else bp}))
def bark(name='bark',c=((.07,.055,.042),(.17,.14,.11))):
    t=mat(name); P=t.pos(); X,Y,Z=t.sep(P); a=t.noise(t.xyz(t.mul(X,9.),t.mul(Y,9.),t.mul(Z,1.6)),1.8,8,.65); return t.end(t.n('BsdfPrincipled',{'Base Color':t.mix(t.map(a,.35,.65),*c),'Roughness':.92,'Normal':t.bump(a,.03,.9)}))
def gold(name='gold'):
    """worn native gold: mostly metal, with a little body colour so that a flake turned away from the light still reads as gold"""
    t=mat(name); r=t.rnd(); c=t.mix(r,(1.0,.64,.15),(1.0,.78,.30)); n=t.bump(t.noise(t.obj(),2.5,4),.35,.7); a=t.n('BsdfPrincipled',{'Base Color':c,'Metallic':1.,'Roughness':t.map(r,0,1,.14,.40),'Normal':n,'Emission Color':(1.,.50,.09),'Emission Strength':.20}); t.m.cycles.emission_sampling='NONE'; return t.end(t.n('MixShader',{0:.20,1:a,2:t.n('BsdfDiffuse',{0:(1.,.60,.12),'Normal':n})}))

"""New dressings (pass 2): the loaf on the ochre key cloth, the cloth close up, coins on boards, evening light, the sun flag."""
import bpy, os, sys, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
for d in(os.path.join(HERE,'..','shared'),HERE):
    if os.path.isdir(d) and d not in sys.path: sys.path.append(d)
import cloth, oldwood
from util import *; import room, things, mats, bread
from gold import Gild, gild
SC=lambda: bpy.context.scene
def boards_old(seed=3,name='oldboards',a=(.36,.235,.135),b=(.165,.090,.045),grey=.12,dust=.35):
    """give the table boards solid old timber instead of the streaky noise"""
    o=bpy.data.objects['boards']; me=o.data; n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); g=np.empty(n,np.float32); me.attributes['gid'].data.foreach_get('value',g); k=np.round((g-.11)/.37).astype(int); rng=np.random.default_rng(seed); wc=np.empty_like(v); rnd=np.zeros(n,np.float32); ed=np.zeros(n,np.float32)
    for i in range(k.max()+1):
        m=k==i; y=v[m,1]; c=(y.min()+y.max())/2; wc[m]=np.c_[v[m,0]+i*3.1,(y-c)*rng.choice([-1,1])+rng.uniform(-.05,.05),v[m,2]+rng.uniform(.05,.13)*rng.choice([-1,1])]; rnd[m]=rng.random(); ed[m]=sst(np.abs(y-c),(y.max()-y.min())/2-.006,(y.max()-y.min())/2)
    x=me.attributes.new('wc','FLOAT_VECTOR','POINT'); x.data.foreach_set('vector',wc.ravel())
    for nm,arr in(('rnd',rnd),('edge',ed),('end',0*ed)): x=me.attributes.new(nm,'FLOAT','POINT'); x.data.foreach_set('value',arr.astype(np.float32))
    M=oldwood.oldwood(name,a,b,grey=grey,dust=dust,bumpk=.55,vary=.4); me.materials.clear(); me.materials.append(M); return M
def ochre(w,d,at,rotz,sheen=1.,mat=None,**kw):
    """the key cloth on the table; things.seat() then finds its surface"""
    from scipy.spatial import cKDTree
    M=mat or cloth.material(sheen=sheen); P,uv=cloth.sheet_points(w,d,**kw); o=cloth._mesh('ochre',P,uv,M,.0009,at,rotz); p=P.reshape(-1,3)@rot((0,0,1),rotz).T+np.asarray(at); things.CL=(cKDTree(p[:,:2]),p[:,2]); return o
def sun(d=None,power=None,col=None,angle=None):
    o=bpy.data.objects['sun']
    if d is not None: o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
    if power is not None: o.data.energy=power
    if col is not None: o.data.color=col
    if angle is not None: o.data.angle=math.radians(angle)
    return o
def scale_fill(k,only=None,tint=None):
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='AREA' and (only is None or o.name in only):
            o.data.energy*=k
            if tint: o.data.color=tint
def flag(objs,d,zmin,dist=.34,shrink=.003):
    """a card with a hole cut to the shape of the subject: the sun reaches the bread and nothing around it"""
    from scipy.spatial import ConvexHull
    d=np.array(d,float); d/=np.linalg.norm(d); u=np.cross(d,[0,0,1]); u/=np.linalg.norm(u); v=np.cross(u,d); P=[]
    for o in objs: a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); P.append(a.reshape(-1,3))
    P=np.concatenate(P); P=P[P[:,2]>zmin]; q=np.c_[P@u,P@v]; h=q[ConvexHull(q).vertices]; c=h.mean(0); t=np.linspace(0,2*np.pi,120,endpoint=False); th=np.arctan2(h[:,1]-c[1],h[:,0]-c[0]); r=np.hypot(*(h-c).T); o=np.argsort(th); R=np.interp(t,th[o],r[o],period=2*np.pi)-shrink
    A=c+R[:,None]*np.c_[np.cos(t),np.sin(t)]; B=c+1.6*np.c_[np.cos(t),np.sin(t)]; m=P.mean(0)@d; w=lambda X: X[:,:1]*u+X[:,1:]*v+(m-dist)*d; j=np.arange(120); j1=(j+1)%120; x=obj('flag',np.r_[w(A),w(B)],np.stack([j,j1,j1+120,j+120],1),smooth=False)
    for k in('camera','diffuse','glossy','transmission','volume_scatter'): setattr(x,'visible_'+k,False)
    return x
def lampprop(at,lit,s=1.,yaw=0.,power=1.):
    """small clay oil lamp with a pinched spout; lit gives flame and light"""
    v,f=lathe(bez([(.0006,0),(.020,.0005),(.030,.005),(.0345,.0115),(.031,.0165),(.022,.0195),(.0165,.0225),(.0140,.0215),(.0135,.0165),(.0006,.011)],70),90,.02,4); a=np.arctan2(v[:,1],v[:,0]); sp=np.exp(-(a/.40)**2)*sst(np.hypot(v[:,0],v[:,1]),.018,.032); v[:,0]+=.027*sp; v[:,1]*=1-.30*sp; v[:,2]+=.0085*sp*sst(v[:,2],.002,.012); v+=np.stack([noise3(v,60,70+i,2) for i in range(3)],1)*.0007; V=things.place(v*s,at,yaw); hc=bez([(-.030,0,.0075),(-.044,0,.013),(-.046,0,.025),(-.034,0,.0285),(-.020,0,.0205)],50); hv,hf,_=tube(hc,.0036,16,cap=False,flat=1.7); M=mats.woody(Gild('lamp',at,1,0),'lampclay',(.18,.085,.045),(.32,.175,.095),.7,0,.6); obj('oillamp',V,f[:,::-1],M); obj('lamphandle',things.place(hv*s,at,yaw),hf,M)
    oil,ff=lathe([(1e-4,0),(.0137,0)],60); 
    n=mat('oil'); n.end(mats.pbsdf(n,Base_Color=(.10,.045,.008,1),Roughness=.04,IOR=1.47)); obj('oilsurf',things.place((oil+[0,0,.0180])*s,at,yaw),ff[:,::-1],n.m)
    tip=np.array([.055,0,.0275]); w=bez([(.030,0,.018),(.044,.001,.0245),tip-[.001,0,0],tip+[.002,0,.004]],14); t,f,_=tube(w,.0016,8,cap=False); n=mat('wick'); n.end(mats.pbsdf(n,Base_Color=(.012,.010,.009,1),Roughness=.95)); obj('wick',things.place(t*s,at,yaw),f,n.m)
    if lit:
        fl,f=lathe(bez([(.0002,0),(.0030,.0025),(.0040,.0065),(.0030,.013),(.0014,.020),(.0002,.027)],30),20); n=mat('flameb'); z=n.attr('fz'); n.end(n.n('Emission',{'Color':n.mix(n.map(z,0,.35),(.25,.35,1.,1),(1.,.62,.22,1)),'Strength':n.map(z,0.,.35,6.,75.)})); n.m.cycles.emission_sampling='NONE'; o=obj('flameb',things.place((fl+tip+[.0015,0,.0015])*s,at,yaw),f,n.m,attrs={'fz':fl[:,2]/.027}); o.visible_diffuse=False; o.visible_shadow=False
        l=bpy.data.lights.new('lampl','POINT'); l.energy=power; l.color=(1.,.56,.24); l.shadow_soft_size=.007*s; q=bpy.data.objects.new('lampl',l); SC().collection.objects.link(q); q.location=things.place([(tip+[.0015,0,.016])*s],at,yaw)[0]; q.visible_glossy=False
def evening(k=.10):
    """sun gone, blue dusk in the openings"""
    sun(power=0.); scale_fill(k,tint=(.42,.58,1.))
    for m,v in(('gl',.10),('gb',.10)):
        for x in bpy.data.materials[m].node_tree.nodes:
            if x.type=='EMISSION': i=x.inputs['Strength']; l=i.links[0].from_socket; bpy.data.materials[m].node_tree.links.remove(i.links[0]); i.default_value=v; x.inputs['Color'].links and bpy.data.materials[m].node_tree.links.remove(x.inputs['Color'].links[0]); x.inputs['Color'].default_value=(.25,.40,.9,1)
LIT=(2.0,-2.45,-.62)          # low sun raking across the cloth towards the camera
def loaf(O,q,macro=False):
    if O.get('clothlit','0')=='1': O.setdefault('world','.03')
    room.build(O); room.table(0); boards_old(); lit=O.get('clothlit','0')=='1'; O.setdefault('ev','.35' if lit else '.62'); at=(0.,.055,.0012)
    o=ochre(.74,.47,(.0,.030,0),.10,sheen=float(O.get('sheen',1.6 if lit else .35)),seed=5,res=.0016/max(q,.5),feet=[(-.0,.025,.094)],
      folds=[(-.27,-.135,.42,.013,.017,.24),(-.10,-.200,.10,.010,.0055,.24),(.235,-.12,2.55,.014,.018,.22),(.13,-.205,.20,.009,.009,.20),(-.30,.10,1.15,.014,.016,.22),(.29,.09,1.75,.013,.015,.24),(.02,.175,.06,.015,.013,.30),(-.19,-.03,.75,.008,.007,.13),(.20,.0,2.2,.009,.008,.14)])
    bread.loaf(at,0.,0,q,few=macro)
    if macro: bpy.data.objects['chunk'].hide_render=True
    if lit:
        for k in('walls','timbers','columns'): bpy.data.objects[k].visible_shadow=False          # the low beam is placed for the cloth, not for the window bars
        sun(LIT,float(O.get('sun',11.)),angle=1.2); scale_fill(.55); bpy.data.objects['bounce'].data.energy*=2.2
    else: sun(power=float(O.get('sun',5.2))); flag([bpy.data.objects['loaf']],(3.1,-.95,-1.5),.024); scale_fill(float(O.get('cool',.8)),only=('court1','court2','right'))
    if macro: cloth.fuzz(o,int(30000*q),box=(-.17,.03,-.17,.03))
def coin(O,q):
    room.build(O); room.table(0); boards_old(a=(.36,.26,.17),b=(.17,.10,.055),dust=.25); ev=O.get('time')=='evening'
    # cloth comes in from the right with its hem running away from us
    C=(.205,-.150); a=.26; o=ochre(.24,.42,(*C,0),a,seed=11,res=.0010/max(q,.6),feet=[(-.078,-.040,.026)],folds=[(-.02,-.13,.9,.008,.010,.12),(.03,.05,1.25,.011,.014,.17),(-.07,.10,.5,.007,.008,.11),(.085,-.06,1.5,.009,.012,.15)])
    G=Gild('coin',(0,-.2,0),1,1.); n=mat('goldpiece'); n.end(n.n('BsdfDiffuse',{'Color':(.8,.6,.2,1)})); gm=mat('puregold'); p=mats.P(gm); H=gm.add(gm.mul(gm.noise(p,260,4,.6),.00022),gm.mul(gm.noise(p,1100,4,.7),.00005)); gild(gm,gm.n('BsdfDiffuse',{'Color':(.8,.6,.2,1)}),G,H,hammer=.45,rough=.16,dirt=gm.map(gm.noise(p,150,5,.7),.46,.68,0,.75),fine=1.)
    bpy.data.materials.remove(n.m); rng=np.random.default_rng(3); b=Bag()
    from scipy.spatial import cKDTree; bo=bpy.data.objects['boards'].data; bv=np.empty(len(bo.vertices)*3,np.float32); bo.vertices.foreach_get('co',bv); bv=bv.reshape(-1,3); bv=bv[bv[:,2]>-.02]; BT=cKDTree(bv[:,:2])
    def down(v,sink=.0002,lift=0.): _,i=BT.query(v[:,:2]); return v-[0,0,np.percentile(v[:,2]-bv[i,2],1.)+sink-lift]
    def disc(R,T,s):
        na,nr=int(300*q),int(70*q); prof=bez([(1e-5,-T/2),(R*.5,-T/2),(R*.93,-T*.46),(R*.992,-T*.2),(R,.0),(R*.992,T*.2),(R*.93,T*.46),(R*.5,T/2),(1e-5,T/2)],nr*2); v,f=lathe(prof,na); r=np.hypot(v[:,0],v[:,1])/R; an=np.c_[v[:,:2]/np.maximum(np.hypot(v[:,0],v[:,1]),1e-6)[:,None],0*r+s]; k=1+.050*noise3(an,1.0,s,2)*r+.010*noise3(an,4,s+1,2)*r; v[:,:2]*=k[:,None]; C2=rng.uniform(-R,R,(40,2)); q2=v[:,:2]
        dish=sum(-rng.uniform(.3,1)*np.exp(-(((q2-c)**2).sum(1))/(rng.uniform(.0018,.0034))**2) for c in C2); v[:,2]+=np.where(v[:,2]>0,.00034*dish,.00022*dish)+.00095*noise3(v,55,s+2,2)*r-.0010*(r**2); return v,f[:,::-1]
    for x,y,R,T,tl,ty,s in((-.026,-.252,.0152,.0011,0,0,80),(.006,-.222,.0136,.0010,0,0,83),(-.0125,-.2325,.0126,.0011,8.5,2.3,86),(-.040,-.204,.0143,.0011,0,0,89),(.004,-.283,.0116,.0010,0,0,92)):
        v,f=disc(R,T,s)
        if tl: v=v@rot((math.cos(ty),math.sin(ty),0),math.radians(tl)).T
        b.add(down(v+[x,y,0],.0002),f)
    u,f=things.ball(int(220*q),int(140*q)); v=u*[.0092,.0066,.0046]; v*=(1+.26*noise3(u,1.0,95)+.09*noise3(u,2.4,96,2)+.018*noise3(u,8,98,2))[:,None]; v[:,2]=np.maximum(v[:,2],np.percentile(v[:,2],20)+.12*(v[:,2]-np.percentile(v[:,2],20))); b.add(down(v+[.034,-.247,0],.0004),f)
    for k in range(5): e=rng.uniform(.0009,.0021); w=u[::7]; uu,ff=things.ball(24,16); v=uu*e*[1.2,.9,.6]; v*=(1+.3*noise3(uu+k,1.3,97,2))[:,None]; v[:,2]=np.maximum(v[:,2],-.25*e); b.add(down(v+[.030+rng.normal(0,.014),-.262+rng.normal(0,.008),0],.0002),ff)
    b.make('goldpieces',gm.m)
    # one bun of worked iron, forged flat on its sides, black scale with bare worn edges
    u,f=things.ball(int(420*q),int(260*q)); s=np.sign(u)*np.abs(u)**.80; s/=(np.abs(s)**2.7).sum(1)[:,None]**(1/2.7); v=s*[.0235,.0150,.0115]; v*=(1+.055*noise3(u,1.1,101,2)+.030*noise3(u,3.6,102,3))[:,None]; Cn=rng.normal(size=(34,3)); Cn/=np.linalg.norm(Cn,axis=1)[:,None]; dent=sum(np.exp(-((u-c)**2).sum(1)/rng.uniform(.22,.40)**2) for c in Cn); v-=u*(.00080*np.tanh(dent*.8))[:,None]; sc=noise3(v,210,103,4,.6); v+=u*(.00035*sc-.0006*sst(noise3(v,130,104,3),.35,.6))[:,None]; v=v@rot((0,0,1),.42).T; v[:,2]-=v[:,2].min()
    x0=np.array([-.078,-.040]); c,sn=math.cos(a),math.sin(a); L=np.array([C[0]+c*x0[0]-sn*x0[1],C[1]+sn*x0[0]+c*x0[1]]); obj('iron',things.seat(v+[*L,0],-.0011),f,iron(1. if ev else float(O.get('rust',.35))))
    if ev:
        evening(.13); O.setdefault('ev','.3'); lampprop((-.115,-.115,0),1,1.25,-.5,power=float(O.get('lamp',2.0))); bo=bpy.data.objects['bounce'].data; bo.energy=2.2; bo.color=(1.,.60,.30)          # a second lamp somewhere in the room, off picture
    else: scale_fill(1.25,only=('court1','court2')); sun((3.1,-1.35,-1.15))
def iron(rust):
    n=mat('iron'); p=mats.P(n); g=n.t.nodes.new('ShaderNodeNewGeometry').outputs['Pointiness']; a=n.noise(p,95,6,.68); b=n.noise(p,480,5,.7); sc=n.map(a,.42,.55); ed=n.map(n.add(g,n.mul(n.m2('SUBTRACT',b,.5),.08)),.515,.555)
    c=n.mix(sc,(.105,.100,.098,1),(.042,.039,.040,1)); c=n.mix(n.mul(ed,.85),c,(.42,.40,.385,1)); r=n.m2('SUBTRACT',n.add(.46,n.mul(b,.28)),n.mul(ed,.16)); me=n.mix(ed,(.55,.55,.55,1),(1,1,1,1))
    ru=n.map(n.add(n.mul(n.noise(n.vmap(p,(2,1,4)),70,6,.72),.8),n.mul(b,.35)),n.add(.80,-.28*rust) if rust else .92,n.add(.92,-.28*rust) if rust else 1.05); rc=n.mix(n.map(b,.32,.66),(.115,.032,.010,1),(.33,.115,.030,1)); ru=n.mul(ru,.92); c=n.mix(ru,c,rc); r=n.mix(ru,n.xyz(r,r,r),(.92,.92,.92,1)); me=n.mix(ru,me,(0,0,0,1))
    H=n.add(n.mul(b,.00035),n.add(n.mul(sc,-.00016),n.mul(ru,.00022))); return n.end(mats.pbsdf(n,Base_Color=c,Metallic=me,Roughness=r,Normal=n.bump(H,1.)))
def hanging(p,power):
    """a small lamp hung above the cup, only ever seen as a reflection in the wine"""
    p=np.array(p,float); fl,f=lathe(bez([(.0002,0),(.0035,.003),(.0046,.0075),(.0034,.015),(.0016,.023),(.0002,.031)],30),20); n=mat('flamec'); n.end(n.n('Emission',{'Color':(1.,.62,.22,1),'Strength':60.})); n.m.cycles.emission_sampling='NONE'; o=obj('flamec',fl*1.3+p,f,n.m); o.visible_diffuse=False; o.visible_shadow=False
    v,f=lathe(bez([(.0006,0),(.026,.001),(.038,.012),(.030,.024),(.0006,.020)],30),50); hl=obj('hanglamp',v+p-[0,0,.032],f[:,::-1],mats.woody(Gild('lamp',tuple(p),1,0),'lampclay2',(.30,.135,.065),(.46,.25,.13),.7,0,.6)); hl.visible_shadow=hl.visible_glossy=False; l=bpy.data.lights.new('lampl','POINT'); l.energy=power; l.color=(1.,.56,.24); l.shadow_soft_size=.010; q=bpy.data.objects.new('lampl',l); SC().collection.objects.link(q); q.location=p+[0,0,.018]; q.visible_glossy=False
def winref(c,cam_az,el,k=4.):
    """four small bright panes that only show as a window reflected in the wine"""
    az=math.radians(cam_az); e=math.radians(el); d=np.array([math.sin(az)*math.cos(e),math.cos(az)*math.cos(e),math.sin(e)]); u=np.cross(d,[0,0,1]); u/=np.linalg.norm(u); w=np.cross(u,d); o=np.array(c)+1.5*d-u*.115+w*.10; b=Bag()
    for i in(0,1):
        for j in(0,1,2): q=o+u*(i*.090-.045)+w*(j*.090-.090); b.add(np.array([q-u*.038-w*.038,q+u*.038-w*.038,q+u*.038+w*.038,q-u*.038+w*.038]),[[0,1,2,3]])
    n=mat('panes'); n.end(n.n('Emission',{'Color':(.80,.89,1.,1),'Strength':k})); n.m.cycles.emission_sampling='NONE'; x=b.make('panes',n.m,smooth=False); x.visible_camera=x.visible_diffuse=x.visible_shadow=False

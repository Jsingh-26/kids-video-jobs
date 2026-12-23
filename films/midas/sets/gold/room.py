"""Table, linen cloth and the dim columned room that the gold reflects. Floor at z=-0.76."""
import bpy, os, numpy as np, math
from util import *; import mats; from gold import Gild
FL=-.76; HERE=os.path.dirname(os.path.abspath(__file__))
def box(b,c,s,**a):
    x,y,z=np.array(s)/2; v=np.array([[i*x,j*y,k*z] for i in(-1,1) for j in(-1,1) for k in(-1,1)])+c; b.add(v,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],**a)
def cloth(g,feet):
    d=np.load(os.path.join(HERE,'cloth.npz')); v=d['v'].astype(float); uv=d['uv'].copy(); from scipy.ndimage import zoom
    k=3; v=np.stack([zoom(v[...,i],k,order=3,mode='nearest',grid_mode=False) for i in range(3)],-1); uv=np.stack([zoom(uv[...,i],k,order=1) for i in range(2)],-1); n,m=v.shape[:2]; z=v[...,2]; on=z>-.004
    from scipy.ndimage import gaussian_filter as gf
    base=.0014; h=np.maximum(z-.0022,0); h=.30*gf(h,3)+.75*gf(h,9); X,Y,pp=v[...,0],v[...,1],v.reshape(-1,3); w1=noise3(pp,3.1,51,2).reshape(z.shape); w2=noise3(pp,9,52,2).reshape(z.shape)
    # the few long soft folds a hand leaves when it straightens a cloth, then the pressed creases from the linen chest
    for ox,oy,an,wd,ht,ln in((-.36,-.24,.35,.013,.0085,.26),(-.40,-.17,.12,.010,.0055,.20),(.36,-.27,2.55,.016,.0060,.22),(.02,-.33,.05,.012,.0065,.22),(-.44,.27,-.75,.013,.0080,.20),(.43,.02,1.25,.010,.0040,.16),(.10,.30,.25,.011,.0060,.20),(-.12,.33,2.9,.010,.0050,.18),(.02,-.10,1.15,.009,.0035,.16)):
        c,s=math.cos(an),math.sin(an); l=(X-ox)*c+(Y-oy)*s; e=-(X-ox)*s+(Y-oy)*c+.030*w1+.004*w2+.5*l*l*np.sign(an-.3); wv=wd*(1+.5*w1+(l/ln)**2*.8); q=e/wv; h=h+ht*np.exp(-(l/ln)**4)*(1+.35*w2)*np.where(q>0,1/(1+(q*1.0)**4),np.exp(-(q*1.35)**2))
    for u0 in(-.17,.17): e=uv[...,0]-u0+.0015*w2; h=h+.0011*np.exp(-np.abs(e)/.006)*(1+.5*w1)
    for v0 in(-.185,.0,.185): e=uv[...,1]-v0+.0015*w2; h=h+.0011*np.exp(-np.abs(e)/.006)*(1+.5*w1)
    for x,y,r in feet: h=h*(sst(np.hypot(v[...,0]-x,v[...,1]-y),r,r+.045)*.97+.03)
    v[...,2]=np.where(on,h+base,z); p=v.reshape(-1,3); v=v+(noise3(p,60,33,3)*.00035).reshape(n,m)[...,None]*[0,0,1]
    U=uv.reshape(-1,2); LX,LY=1.02,.74; e=np.minimum(LX/2-np.abs(U[:,0]),9); band=lambda a,b:((e>a)&(e<b)).astype(float); st=np.maximum.reduce([band(.045,.060),band(.066,.0695),band(.0355,.039)])
    M=mats.linen(Gild('cloth',(.55,-.3,.0),1.15,g)); o=obj('cloth',v.reshape(-1,3),gridfaces(n,m),M,uv=U,attrs={'stripe':st}); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=.0007; s.offset=-1
    rng=np.random.default_rng(12); b=Bag()                       # knotted fringe on the two short ends
    for i0,i1 in((0,3),(n-1,n-4)):
        for j in range(3,m-3,3):
            a=v[i0,j]; dr=a-v[i1,j]; dr/=np.linalg.norm(dr); L=rng.uniform(.018,.030); q=np.linspace(0,1,7)[:,None]; c=a+dr*q*L+np.c_[0*q,q**1.5*rng.normal(0,.006),0*q]; c[:,2]=np.maximum(c[:,2]-q[:,0]*.002,.0008) if a[2]>-.002 else c[:,2]-q[:,0]**1.5*.010; t,f,_=tube(c,np.array([.0008,.0010,.0007,.0007,.0007,.0006,.0004]),6,cap=False); b.add(t,f)
    b.make('fringe',mats.woody(Gild('cloth',(.55,-.3,.0),1.15,g),'fringe',(.62,.52,.38),(.72,.63,.49),.85,0)); from scipy.spatial import cKDTree; p=v.reshape(-1,3); return cKDTree(p[:,:2]),p[:,2]
def table(g):
    b=Bag(); rng=np.random.default_rng(2); y=-.50
    for i,w in enumerate((.205,.262,.188,.240,.215)):          # five old boards, edges rounded by use
        nx,ny=360,44; x=np.linspace(-.92,.92,nx)[:,None]; t=np.linspace(-1,1,ny)[None]; t=np.sign(t)*(1-(1-np.abs(t))**1.6); yy=y+w/2+t*(w/2-.0012)+.0012*np.sin(x*5+i*2); r=.0045; e=(1-np.abs(t))*w/2; z=-r*(1-np.sqrt(np.clip(1-(1-np.clip(e/r,0,1))**2,0,1)))-.0010*np.abs(t)**3+rng.normal(0,.0005); X=x+0*t; p=np.stack([X*2.2,yy*9+i,0*X],-1).reshape(-1,3); z=z+(.0009*noise3(p,2.2,5,3)).reshape(X.shape); V=np.stack([X,yy,z],-1); V=np.concatenate([V[:,:1]-[0,0,.032],V,V[:,-1:]-[0,0,.032]],1); b.add(V.reshape(-1,3),gridfaces(nx,ny+2,flip=True)[:,::-1],gid=i*.37+.11); y+=w
    G=Gild('wood',(.6,-.5,0),2.2,g); b.make('boards',mats.wood(G)); u=Bag(); box(u,(0,.05,-.075),(1.7,.92,.075),gid=.7)
    for x in(-.8,.8):
        for yy in(-.40,.47): box(u,(x,yy,-.40),(.075,.075,.72),gid=.5)
    u.make('apron',bpy.data.materials['wood'],smooth=False)
def plain(name,a,b,rough=.8,sc=3.,bump=.004,extra=None):
    n=mat(name); p=mats.P(n); f=n.noise(p,sc,8,.62); c=n.mix(n.map(f,.3,.7),(*a,1),(*b,1)); c=n.mix(n.map(n.noise(p,sc*9,5,.7),.58,.72,0,.4),c,(a[0]*.45,a[1]*.45,a[2]*.45,1))
    if extra: c=extra(n,p,c)
    lp=n.t.nodes.new('ShaderNodeLightPath'); avg=tuple(.5*(x+y) for x,y in zip(a,b))+(1,); return n.end(n.n('MixShader',{0:n.m2('MAXIMUM',lp.outputs['Is Diffuse Ray'],n.m2('GREATER_THAN',lp.outputs['Ray Depth'],1.5)),2:n.n('BsdfDiffuse',{'Color':avg}),1:mats.pbsdf(n,Base_Color=c,Roughness=rough,Normal=n.bump(n.add(n.mul(f,bump*2),n.mul(n.noise(p,sc*14,5,.7),bump*.5)),1.))}))
def glow(name,fn):
    n=mat(name); p=mats.P(n); c,s=fn(n,p); n.end(n.n('Emission',{'Color':c,'Strength':s})); n.m.cycles.emission_sampling='NONE'; return n.m
def area(name,loc,to,w,h,power,col,spread=180,cam=False,glossy=True):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size,l.size_y=w,h; l.energy=power; l.color=col; l.spread=math.radians(spread); o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=cam; o.visible_glossy=glossy; return o
def things_ball():
    import things; return things.ball(12,9)
def build(O):
    sc=bpy.context.scene; W=sc.world=bpy.data.worlds.new('w'); n=NT(W); n.end(n.n('Background',{'Color':(.42,.58,.95,1),'Strength':float(O.get('world',.10))}))
    def dado(n,p,c):
        z=n.sep(p)[2]; r=n.map(z,.10,.115,1,0); c=n.mix(n.mul(r,n.map(n.noise(p,9,6,.7),.30,.42)),c,(.20,.050,.030,1)); l=n.mul(n.map(z,.150,.155),n.map(z,.175,.18,1,0)); return n.mix(l,c,(.05,.05,.07,1))
    wall=plain('plaster',(.27,.185,.110),(.42,.31,.20),.88,2.2,.004,dado); wd=plain('timber',(.085,.040,.020),(.17,.085,.042),.6,7,.004); red=plain('redcol',(.20,.040,.022),(.32,.080,.045),.55,5,.003); st=plain('flag',(.13,.105,.080),(.25,.205,.155),.6,2.5,.006)
    def pebbles(n,p,c):          # pebble mosaic in loose geometric patches, like the famous floor at Gordion
        s=n.sep(p); u,v=n.mul(n.add(s[0],s[1]),1.9),n.mul(n.m2('SUBTRACT',s[0],s[1]),1.9); k=n.white(n.xyz(n.m2('FLOOR',u),n.m2('FLOOR',v),2)); a=n.m2('ABSOLUTE',n.m2('SUBTRACT',n.m2('FRACT',u),.5)); b=n.m2('ABSOLUTE',n.m2('SUBTRACT',n.m2('FRACT',v),.5)); d=n.m2('MAXIMUM',a,b); r2=n.m2('GREATER_THAN',n.m2('FRACT',n.mul(d,n.add(3.,n.mul(n.m2('GREATER_THAN',k,.5),3.)))),.5); col=n.mix(n.m2('GREATER_THAN',k,.55),(.20,.045,.030,1),(.045,.055,.085,1)); q=n.vor(p,26,'F1'); c=n.mix(n.mul(r2,.85),(.40,.30,.19,1),col); return n.mix(n.map(q,.35,.62),c,(.07,.055,.04,1))
    fm=plain('pebble',(.13,.105,.080),(.25,.205,.155),.42,2.5,.004,pebbles)
    X0,X1,Y0,Y1,H=-3.0,4.2,-3.6,6.4,3.1; T=.35; w=Bag()
    # left wall with two tall windows; back wall with a doorway; right wall; wall behind the camera open to a shaded court
    def holed(b,ax,at,lo,hi,holes):
        cuts=[lo]+[c for h in holes for c in h[:2]]+[hi]
        def seg(a0,a1,z0,z1):
            if a1-a0<1e-4 or z1-z0<1e-4: return
            c=[(a0+a1)/2,(z0+z1)/2]; box(b,(at,c[0],c[1]) if ax=='x' else (c[0],at,c[1]),(T,a1-a0,z1-z0) if ax=='x' else (a1-a0,T,z1-z0))
        for i in range(0,len(cuts),2): seg(cuts[i],cuts[i+1],FL,H+FL)
        for a0,a1,z0,z1 in holes: seg(a0,a1,FL,z0); seg(a0,a1,z1,H+FL)
    WIN=[(.42,2.45,.02,2.25),(3.3,4.4,.02,1.95)]; DOOR=[(.35,1.75,FL,1.55)]; holed(w,'x',X0-T/2,Y0,Y1,WIN); holed(w,'y',Y1+T/2,X0,X1,DOOR); holed(w,'x',X1+T/2,Y0,Y1,[(-1.8,.4,.1,1.9)]); holed(w,'y',Y0-T/2,X0,X1,[(-1.9,.3,FL,1.8),(1.1,3.2,FL,1.8)]); w.make('walls',wall,smooth=False)
    f=Bag(); box(f,((X0+X1)/2,(Y0+Y1)/2,FL-.05),(X1-X0+1,Y1-Y0+1,.1)); f.make('floor',fm,smooth=False); c=Bag(); box(c,((X0+X1)/2,(Y0+Y1)/2,H+FL+.12),(X1-X0+1,Y1-Y0+1,.08))
    for y in np.arange(Y0+.3,Y1,.62): box(c,((X0+X1)/2,y,H+FL+.02),(X1-X0+.4,.15,.19))
    for a,b2,z0,z1 in WIN:          # window frames, mullion and transoms
        for y in(a+.03,(a+b2)/2,b2-.03): box(c,(X0-.12,y,(z0+z1)/2),(.07,.055,z1-z0))
        for z in(z0+.03,z0+.48,z0+1.02,z1-.03): box(c,(X0-.12,(a+b2)/2,z),(.06,b2-a,.045))
    for x in(.35,1.75): box(c,(x,Y1-.02,(FL+1.55)/2),(.13,.12,1.55-FL))
    box(c,(1.05,Y1-.02,1.61),(1.7,.13,.16)); c.make('timbers',wd,smooth=False)
    k=Bag(); b3=Bag()
    for x,y in((-1.35,2.6),(-1.35,4.6),(2.35,2.9),(2.35,4.8),(-1.5,-2.0),(2.4,-1.9)):
        z=np.linspace(FL+.05,H+FL-.36,90)[:,None]; t=np.linspace(0,2*np.pi,72,endpoint=False)[None]; sq=lambda c: np.sign(c)*np.abs(c)**.62; tp=1-.10*(z-FL)/H; X=.118*sq(np.cos(t))*tp; Y=.118*sq(np.sin(t))*tp; v=np.stack([X,Y,z+0*t],-1).reshape(-1,3); w=noise3(v*[1,1,.35]+[x,y,0],9,int(abs(x*7+y)),3); v[:,:2]*=(1+.05*w)[:,None]; v[:,0]+=.02*np.sin(v[:,2]*1.7+x*3); k.add(v+[x,y,0],gridfaces(90,72,wrap=True)); v,ff=lathe([(.02,FL+.07),(.19,FL+.07),(.215,FL+.05),(.225,FL)],40,.05,int(x*3)); b3.add(v+[x,y,0],ff); box(k,(x,y,H+FL-.29),(.62,.20,.17)); box(k,(x,y,H+FL-.14),(.20,1.7,.16))
    k.make('columns',plain('posts',(.135,.075,.040),(.27,.165,.095),.7,5,.004)); b3.make('bases',st)
    # things along the back: storage jars, a bench with folded textiles, a hanging
    j=Bag()
    for x,y,s in((-2.2,5.6,1.),(-1.75,5.9,.8),(-.55,5.95,1.1),(3.3,5.7,1.05),(2.75,6.0,.75),(-2.55,2.75,.62)):
        v,ff=lathe(bez([(.10,0),(.17,.12),(.25,.38),(.23,.62),(.12,.80),(.105,.88),(.15,.95),(.11,.94)],40),56,.02,int(x*9)); j.add(v*s+[x,y,FL],ff)
    j.make('jars',plain('jarclay',(.30,.135,.060),(.46,.24,.12),.7,6)); b4=Bag(); box(b4,(3.3,3.6,FL+.42),(.55,1.6,.06)); [box(b4,(3.3,y,FL+.2),(.5,.08,.4)) for y in(2.95,4.25)]; b4.make('bench',wd,smooth=False)
    x=np.linspace(0,1,80)[:,None]; z=np.linspace(0,1,30)[None]; V=np.stack([-1.0+x*1.05+0*z,6.33-.045*np.sin(x*38+z*1.5)*(.4+z)-.03,1.5-z*1.5-.03*np.sin(x*9.42)**2*(1-z)],-1).reshape(-1,3); 
    def stripes(n,p,c): zz=n.m2('FRACT',n.mul(n.sep(p)[2],4.2)); return n.mix(n.map(zz,.30,.31),n.mix(n.map(zz,.12,.13),c,(.55,.42,.22,1)),(.045,.065,.13,1))
    obj('hanging',V,gridfaces(80,30),plain('dyed',(.26,.035,.030),(.36,.060,.045),.9,8,.002,stripes))
    # middle distance: a low stand with bronze bowls, a cauldron on a tripod, small oil lamps burning
    m=Bag(); br=Bag(); box(m,(-.25,2.75,-.36),(1.25,.55,.05)); [box(m,(x,y,-.57),(.05,.05,.40)) for x in(-.80,.30) for y in(2.53,2.97)]; box(m,(2.05,3.45,-.30),(.9,.5,.05)); [box(m,(x,3.45,-.54),(.05,.42,.44)) for x in(1.68,2.42)]; m.make('stand',wd,smooth=False); bowl=bez([(.001,.004),(.07,.012),(.12,.05),(.135,.075),(.131,.077),(.115,.052),(.06,.02),(.001,.014)],40)
    for x,y,z,s in((-.62,2.70,-.335,1.),(-.30,2.86,-.335,.8),(.12,2.68,-.335,.9),(1.9,3.4,-.275,1.1),(2.25,3.5,-.275,.7)): v,ff=lathe(bowl*s,56); br.add(v+[x,y,z],ff)
    v,ff=lathe(bez([(.001,0),(.16,.04),(.27,.17),(.29,.30),(.235,.42),(.215,.47),(.25,.50),(.24,.505),(.20,.47),(.22,.42)],50),64); br.add(v+[1.32,4.0,FL+.42],ff)
    for a in(0,2.1,4.2): v,ff,_=tube(bez([(1.32+.27*math.cos(a),4.0+.27*math.sin(a),FL+.62),(1.32+.29*math.cos(a),4.0+.29*math.sin(a),FL+.35),(1.32+.36*math.cos(a),4.0+.36*math.sin(a),FL)],12),.014,8,cap=False); br.add(v,ff)
    n=mat('bronzeware'); p=mats.P(n); n.end(mats.pbsdf(n,Base_Color=n.mix(n.noise(p,14,5),(.42,.22,.09,1),(.75,.46,.20,1)),Metallic=1.,Roughness=n.add(.2,n.mul(n.noise(p,25,4),.2)))); br.make('bronzeware',bpy.data.materials['bronzeware'])
    fl=Bag(); lm=Bag()
    for x,y,z in((-.50,2.60,-.335),(-.02,2.90,-.335),(.29,2.62,-.335),(2.08,3.30,-.275)): v,ff=lathe([(.001,0),(.035,.004),(.045,.02),(.03,.034),(.001,.036)],24); lm.add(v+[x,y,z],ff); u,ff=things_ball(); fl.add(u*[.0045,.0045,.013]*np.where(u[:,2:]>0,1.,.55)+[x+.040,y,z+.043],ff)
    lm.make('lamps',bpy.data.materials['jarclay']); fo=fl.make('flames',glow('flame',lambda n,p:((1.,.50,.14,1),float(O.get('flame',55.))))); fo.visible_diffuse=False
    # what the openings show: a sunny garden and sky, out of focus
    def garden(k):
        def fn(n,p):
            z=n.sep(p)[2]; a=n.noise(p,2.3,6,.62); q=n.noise(n.vmap(p,(3,3,3)),7,5,.65); leaf=n.mix(n.map(q,.35,.68),(.055,.115,.020,1),(.62,.72,.20,1)); leaf=n.mix(n.map(q,.62,.74),leaf,(1.,.93,.55,1)); sky=n.mix(n.map(z,.6,3.),(1.,.86,.66,1),(.50,.70,1.,1)); h=n.add(z,n.mul(n.m2('SUBTRACT',a,.5),2.6)); c=n.mix(n.map(h,.55,.95),leaf,sky); g=n.map(z,-.5,-.25,1,0); return n.mix(.62,n.mix(g,c,n.mix(n.map(a,.42,.58),(.42,.32,.18,1),(1.,.78,.48,1))),(1.,.93,.80,1)),n.mul(n.map(h,.55,.95,.50,1.25),k)
        return fn
    pl=Bag(); pl.add(np.array([[-1.5,8.6,-1],[3.6,8.6,-1],[3.6,8.6,4],[-1.5,8.6,4]]),[[0,1,2,3]]); pl.make('garden_back',glow('gb',garden(float(O.get('door',9.)))),smooth=False); pl=Bag(); pl.add(np.array([[-5.2,-1,-1.5],[-5.2,7,-1.5],[-5.2,7,4],[-5.2,-1,4]]),[[0,1,2,3]]); o=pl.make('garden_left',glow('gl',garden(float(O.get('win',6.)))),smooth=False); o.visible_shadow=False
    for o in(bpy.data.objects['garden_left'],bpy.data.objects['garden_back']): o.visible_diffuse=False
    # light: low warm sun through the window, sky in every opening
    s=bpy.data.lights.new('sun','SUN'); s.energy=float(O.get('sun',9.5)); s.color=(1.,.74,.47); s.angle=math.radians(1.6); so=bpy.data.objects.new('sun',s); sc.collection.objects.link(so); d=Vector((3.1,-.95,-1.50)); so.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); so.location=(-6,3,3)
    f=float(O.get('fill',.5)); area('sky1',(X0-.05,1.43,1.13),(X0+2,1.2,.75),1.9,2.1,64,(.86,.92,1.)); area('sky2',(X0-.05,3.85,1.0),(X0+2,3.6,.75),1.05,1.85,34,(.86,.92,1.)); area('door',(1.05,Y1-.1,.4),(1.05,0,.0),1.35,2.2,42,(1.,.88,.70))
    area('court1',(-.8,Y0+.05,.55),(-.5,0,.0),2.1,2.3,30*f,(.74,.86,1.)); area('court2',(2.15,Y0+.05,.55),(1.4,0,.0),2.0,2.3,32*f,(.74,.86,1.)); area('right',(X1-.05,-.7,1.0),(0,0,0),2.1,1.7,24*f,(.80,.88,1.)); area('bounce',(1.15,-1.35,.80),(0,0,.05),1.1,.75,float(O.get('bounce',6.)),(1.,.90,.76))

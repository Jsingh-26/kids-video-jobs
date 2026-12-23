"""AKROTIRI: upstairs room of the West House, Triangle Square and the street to the sea.
python scene.py OUT.png --cam window|sill|square|street|facade|room|shelf|toilet|jars --light dawn|morning|noon|golden|ashdark --state clean|quake|pumice|packed|today ..."""
import sys, os, argparse, math, time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
ap=argparse.ArgumentParser(); A=ap.add_argument
A('out'); A('--cam',default='window'); A('--light',default='morning'); A('--state',default='clean'); A('--w',type=int,default=1920); A('--h',type=int,default=1080); A('--spp',type=int,default=128)
A('--exr',action='store_true'); A('--dev',default='CPU'); A('--threads',type=int,default=2); A('--crop',default=''); A('--jug',default='auto',help='auto|on|off (auto: on after the quake, off when clean)'); A('--nofall',action='store_true',help='no falling pumice in the frame (add it in the edit)')
A('--beds',default='auto',help='auto|on|off (auto = off)'); A('--batch',default='',help='more pictures from the same built set: "out.jpg,light[,view[,w,h,spp]];..." (view = another camera of the same place: room/shelf, toilet/toiletlow)'); A('--lamp',default='auto',help='auto|on|off: small oil lamp on the sill (auto: with light night)'); A('--dn',type=float,default=1.,help='share of the denoised picture, rest is the raw render'); A('--sharp',type=float,default=1.); A('--thinash',action='store_true',help='thin even ash on the sill (quake state)'); A('--grime',type=float,default=1.,help='contact dirt, 0 = off (about a fifth faster)'); A('--ev',type=float,default=0.); A('--grain',type=float,default=0.); A('--blend',default='',help='also save the built scene as .blend'); a=ap.parse_args()
VIEW=a.cam; a.cam='room' if VIEW=='shelf' else 'toilet' if VIEW=='toiletclose' else a.cam          # shelf = close view of the dust ring, same room
import bpy, numpy as np
from mathutils import Vector
import geo as g, geo2 as g2, geo3 as g3, mats as M
M.GRIME=a.grime
T0=time.time(); R=np.random.default_rng(4); rad=math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
QUAKE=a.state in('quake','pumice','packed','today'); PUM=a.state=='pumice'; SMALL=a.cam in('toilet','toiletlow','jars','plaster'); PACK=a.state=='packed'; TODAY=a.state=='today'; INSIDE=a.cam in('window','sill','room') or SMALL; TOWN=not SMALL and not PACK and a.cam!='room'; ASH={'clean':0.,'quake':.06,'pumice':.55,'packed':.0,'today':.12}[a.state]; CR=1. if QUAKE else .0
# ------------------------------------------------------------------ light states: sun height, bearing, sun colour/strength, sky strength, haze
LS={ # el, az, sun rgb, sun W, sky k, haze rgb, haze k, haze D, look, ev outside, ev inside
 'dawn':(4.,63.,(1.,.50,.26),2.2,1.,(.62,.62,.74),.0,900,'AgX - Medium High Contrast',0,0),
 'morning':(56.,105.,(1.,.93,.83),4.6,1.,(.55,.70,.95),.0,2600,'AgX - Medium High Contrast',0,0),
 'noon':(76.,180.,(1.,.965,.90),5.0,1.,(.62,.74,.95),.0,2400,'AgX - Medium High Contrast',0,0),
 'golden':(12.,288.,(1.,.60,.29),4.0,1.,(.95,.72,.50),.0,900,'AgX - Medium High Contrast',0,0),
 'ashdark':(40.,150.,(1.,.8,.55),.0,1.,(.36,.31,.22),.0,75,'AgX - Medium High Contrast',0,0)}
import tune; LS=tune.LS                                   # numbers live in tune.py so grading never touches geometry
L=LS[a.light]
# ------------------------------------------------------------------ ground
def G(x,y): d=np.maximum(0,-14-np.asarray(y)); return np.where(d<30,-.05*d,-1.5-.085*(d-30))
AX=lambda t,o=0.:(1.35+.07*t+o*.9976, -16-t+o*.07)          # street axis
import tune as tn; p_cam=tn.CAMS[a.cam][0]
# ------------------------------------------------------------------ materials
clay=M.clay3(ASH*.8,CR,ruin=.12 if TODAY else 0.); clay2=clay; claym=M.clay3(ASH*.8,CR,'claynear',0.,1.25); woodg=M.wood('woodgrey','#4b453d','#a49a88',ASH*.7,emb=True); SOOT=(-.37,4.93); lime=M.lime(0.,CR,soot=SOOT); limew=M.lime(0.,CR,'limewin',True,SOOT); lime=M.lime3('limeroom',floorz=2.8,hands=((-1.12,5.2,3.95,.20,.3,.42),(.30,5.2,3.85,.17,.3,.45),(-1.0,5.45,3.9,.10,.4,.5))) if a.cam=='room' else lime
ashl=M.stone('ashlar',['#6a5743','#85705a','#94806a','#74614c','#a08d72','#8a765e'],ASH*.8,emb=True); tuff=M.stone('tuff',['#a8997d','#96876c','#b9aa8b','#8a7b62','#ab9a7a'],ASH*.8,emb=True); lava=M.stone('lava',['#5a4f45','#6e6051','#4a433e','#7d6a54'],ASH*.8)
SA=.0 if a.state in('clean','today','packed') else (.62 if a.thinash else .16) if a.state=='quake' else .42; sillm=M.stone('sillstone',['#7d6f5b','#8b7c66'] if a.thinash else ['#b3a48a','#c0b196'],SA,sc=1.6,ring=(-.165,.42,.0585,-.31) if a.state in('quake','pumice') else None,polish=.32)
rub=M.stone('rubble',['#7b6b59','#978670','#84695a','#6b655c','#b5a588','#8d7a63'],ASH*.7,sc=2.,bk=.12); wood=M.wood(ash=ASH*.7,emb=True); woodi=M.wood('woodin','#55402c','#97795a',0.,emb=True,smcol='#ddd0b6'); woodp=M.wood('woodpale','#6b5439','#b8996e',ASH*.7); pot=M.pot(ash=ASH*.6,c0='#7d5238',c1='#b58a63'); potp=M.pot('potpaint','#b99a6e','#d9c199',True,0.); straw=M.straw(ash=ASH*.5,c0='#7d653f',c1='#bfa673'); reed=M.straw('reed','#8a7347','#cdb57f',ASH*.5); cord=M.straw('cord','#7d6644','#b9a074'); cloth=M.cloth(); clothr=M.cloth('clothred','#8a4a34','#b98a66'); lead=M.pot('loomclay','#6f5139','#9c7a58',False,ASH)
TINT=[(1.,.95,.87),(1.18,1.16,1.12),(.84,.80,.76),(1.08,.92,.74),(.95,.98,1.0),(1.22,1.17,1.05),(.86,.74,.60),(1.04,.88,.76)]
STREETH={'W1','W2','W3','W4','W2b','X1','X2','X3','X4'}
def lod(nm,v):
    if nm.startswith('far'): return v if a.cam!='square' else .16
    if a.cam=='street': return {'W1':.024,'X1':.024,'X2':.026,'W2':.03,'A':.05,'F':.05}.get(nm,.045 if nm in STREETH else .09)
    if a.cam=='facade': return {'west':.024,'E3':.05,'D':.045}.get(nm,.09)
    if a.cam=='square': return {'B':.036,'C':.03,'D':.03,'E3':.034,'west':.026}.get(nm,.05 if nm in('A','F') else .1)
    return {'B':.04,'E3':.045,'A':.036,'F':.034,'W1':.036,'X1':.038,'X2':.045,'west':.07,'C':.09,'D':.07}.get(nm,.055)
def proxy(nm,x0,x1,y0,y1,z0,z1,loc,rz,mat): V,F=g.csg([(x0,x1,y0,y1,z0,z1)],[]); g.mesh(nm+'_px',V,F,{},mat,smooth=False,loc=loc,rz=rz)
walls=[]; H=[2.8,3.3]
LOWROOF={'A','A2','F','F2','W1','W2','W3','X1','X4','bk1','bk3'}
def boxes_house(w,d,top,roof,ops,extra=()):
    add=[(0,w,0,d,-.9,top)]; sub=[(.34,w-.34,.34,d-.34,roof,top+1)]
    for o in ops:
        x,z,ow,oh=o[:4]; sub+=[(x,x+ow,-1,.5,z,z+oh),(max(.3,x-.35),min(w-.3,x+ow+.35),.45,min(d-.35,2.1),z-.25,z+oh+.25)]
    return add,sub+list(extra)
def part(q,face=0.,x0=None,x1=None):
    """mark how far each vertex stands out of the plaster (attribute pl) before the part is moved"""
    V,F,At=q; At=dict(At); o=-(V[:,1]-face)
    if x0 is not None: o=np.maximum(o,-(V[:,0]-x0))
    if x1 is not None: o=np.maximum(o,V[:,0]-x1)
    At['pl']=(np.clip(1-o/.022,0,1)*(o>-.06)).astype(np.float32); return V,F,At
def quoins(x,z0,z1,seed,side,st,proud=.0,face=0.,every=1.,short=()):
    r=np.random.default_rng(seed); z=z0;i=0
    while z<z1-.12:
        h=r.uniform(.24,.42); l=(r.uniform(.5,.8) if i%2 else r.uniform(.26,.42)); dp=(r.uniform(.28,.4) if i%2 else r.uniform(.5,.7)); l=min(l,.31) if any(p<z+h and z<q for p,q in short) else l; pr=proud+r.normal(0,.004)
        if r.random()<every: V,F,At=g.rbox((l,dp,h-.012),.012,9,seed*100+i,.009); V=V+[x+(l/2-pr if side<0 else -l/2+pr),face+dp/2-pr,z+h/2]; st.append(part((V,F,At),face,x if side<0 else None,x if side>0 else None))
        z+=h;i+=1
def band(x0,x1,z,h,seed,st,proud=.012,back=.22,face=0.,keep=.55):
    r=np.random.default_rng(seed); x=x0;i=0
    while x<x1-.1:
        l=min(r.uniform(.6,1.35),x1-x); l=x1-x if x1-x-l<.25 else l; V,F,At=g.rbox((l-.012,back,h*r.uniform(.9,1.05)),.012,8,seed*100+50+i,.008); r.random()<keep and st.append(part((V+[x+l/2,face+back/2-proud+r.normal(0,.005),z+h/2+r.normal(0,.008)],F,At),face)); x+=l;i+=1
def dress_opening(o,seed,st,wd,door=False,surround=True,face=0.):
    surround='a' in o[4] and seed%2==0; x,z,w,h=o[:4]; r=np.random.default_rng(seed); k=seed*13; f=face
    lin=lambda q:(q[2].__setitem__('pl',q[2]['pl']*(.52+.45*np.clip((np.maximum(x-q[0][:,0],q[0][:,0]-x-w)-.02)/.16,0,1)).astype(np.float32)),q)[1]      # plaster laps over the bearing ends only
    e0,e1=r.uniform(.14,.36,2); d=r.uniform(.12,.155); wd.append(lin(part(g2.log((x-e0,f+d*.5-.030,z+h+d*.30),(x+w+e1,f+d*.5-.026,z+h+d*.31+r.normal(0,.008)),d,k,.75,.08,flat=.92),f))); wd.append(part(g2.log((x-.2,f+.27,z+h+.055),(x+w+.2,f+.27,z+h+.055),.12,k+1,.5),f)); wd.append(part(g2.log((x-.2,f+.42,z+h+.055),(x+w+.2,f+.42,z+h+.055),.12,k+2,.5),f))
    if r.random()<.7 or door:
        for sx in(x+.035,x+w-.035): wd.append(part(g2.log((sx,f+.17,z-.02),(sx+r.normal(0,.01),f+.17,z+h+.03),.105,k+3+int(sx*10),.6),f))
    if surround:
        for sd in(-1,1):
            zz=z
            while zz<z+h-.1:
                hh=min(r.uniform(.26,.44),z+h-zz); l=r.uniform(.2,.46); V,F,At=g.rbox((l,.3,hh-.012),.012,8,k+int(zz*50)+sd+9,.009); st.append(part((V+[(x-l/2+.012) if sd<0 else (x+w+l/2-.012),f+.142+r.normal(0,.005),zz+hh/2],F,At),f)); zz+=hh
    if not door:
        if surround or r.random()<.45: V,F,At=g.rbox((w+r.uniform(.1,.3),.5,.075),.018,10,k+77,.012); st.append(part((V+[x+w/2+r.normal(0,.03),f+.25-r.uniform(.03,.05),z-.034],F,At),f))
    else: V,F,At=g.rbox((w+.3,.62,.16),.035,14,k+78,.02); V[:,2]-=.035*np.exp(-((V[:,0])/(w*.3))**2)*(V[:,2]>0); st.append((V+[x+w/2,f-.02,z-.03],F,At))
    if 'l' in o[4]: V,F,At=g2.lattice(w-.08,h,seed); wd.append((V+[x+.04,f+.14,z],F,At))
def poles(x0,x1,z,seed,wd,face=0.,step=.62,miss=.80):
    """roof poles: round, uneven, mostly buried"""
    r=np.random.default_rng(seed); x=x0
    while x<x1:
        if r.random()>miss: d=r.uniform(.085,.14); zz=z+r.normal(0,.018); L=r.choice([r.uniform(.015,.05),r.uniform(.06,.24)],p=[.4,.6]); wd.append(part(g2.log((x,face+.35,zz),(x+r.normal(0,.03),face-L,zz+r.normal(0,.02)),d,seed*9+int(x*10),0.,.05,n=5),face))
        x+=step*r.uniform(.75,1.3)
def stains(V,ops,sp,roof,seed,face=0.,poles_z=None):
    """damp foot, dark runs under spouts and sill ends, pale runs under poles"""
    x,y,z=V.T; q=np.c_[x,y*0+seed,z]; ft=np.clip(1.15-z/(.55+.45*fb(np.c_[x,x*0+seed,x*0],.8,3,seed)),0,1); dm=ft*.95; run=z*0
    for s_ in sp: wx=s_+.10*fb(np.c_[z*1.1,z*0+s_,z*0],1.,2,seed)+.02; wd_=.07+.05*(roof-z)/3; dm=np.maximum(dm,np.exp(-((x-wx)/wd_)**2)*np.clip((roof+.05-z)*6,0,1)*np.clip(1.15-(roof-z)/4.5,.25,1))
    r=np.random.default_rng(seed+77)
    for o in ops:
        if o[4][0]=='d': continue
        for e in(o[0]-.02,o[0]+o[2]+.02,o[0]+o[2]*r.uniform(.2,.8)):
            L=r.uniform(.4,1.5); u=(o[1]-.03-z)/L; dm=np.maximum(dm,.75*r.uniform(.4,1)*np.exp(-((x-e-.02*np.sin(z*5+e))/(.045+.03*np.clip(u,0,1)))**2)*(u>0)*np.clip(1.1-u,0,1))
    if poles_z is not None: run=np.clip(1-(poles_z-z)/1.1,0,1)*(z<poles_z)*np.clip(fb(np.c_[x*2.1,x*0+seed,z*.2],1.,3,seed+5)*2.2,0,1)
    k=(y<face+.3); return {'damp':(dm*k).astype(np.float32),'run':(run*k).astype(np.float32)}
fb=g.fbm
HOUSES=[]
def house(name,org,th,w,d,n,ops,seed,vox=.035,quo=(0,0),bands=(),mat=None,spouts=(),sub=(),detail=True,tint=None,**k):
    """n storeys; ops (x,z,w,h,kind) kind d door, w window, l lattice, a cut stone surround; local front at y=0 facing -y"""
    roof=[0,2.8,6.1,8.9][n]; top=roof+(.20 if name in LOWROOF else .36); z0=float(G(*org[:2])) if len(org)==2 else org[2]; o=list(ops); r=np.random.default_rng(seed)
    D=d; d=min(d,2.5); proxy(name,.12,w-.12,d-.05,D,-.9,top-.08,(org[0],org[1],z0),th,clay)
    if (a.cam in('square','facade') and name in STREETH) or (a.cam=='street' and name in('C','D','B','E3')) or name.startswith('far'): detail=False
    A_,B_=boxes_house(w,d,top,roof,o,sub); vox=lod(name,vox); V,F,At=g.wall(name,A_,B_,vox,seed,amp=1.05,sag=.0,soft=2 if vox>.05 else 3,chip=1.5); At=dict(At); pz=roof-.25; V=V.copy(); At['loss']=g3.loss(V,At['edge'],seed,roof,amt=(.05 if QUAKE else 0.)-(.0 if vox<.08 else .06)); At['inn']=((V[:,1]>.40)&(V[:,2]<roof-.04)&(V[:,0]>.05)&(V[:,0]<w-.05)).astype(np.float32); At['cap']=np.clip((V[:,2]-roof-(.06 if name in LOWROOF else .22))/.08,0,1).astype(np.float32)*(V[:,2]>roof)+((V[:,2]>roof-.05)&(V[:,1]>.36)&(V[:,2]<roof+.1)); V-=g.normals(V,F)*(.030*g.sstep(-.02,.06,At['loss'])*(V[:,1]<d-.1))[:,None]
    At.update(stains(V,o,spouts,roof,seed,poles_z=pz)); fin=lambda V:g2.warp(V+np.stack([V[:,0]*0,.013*np.maximum(V[:,2],0),V[:,2]*0],1),seed)
    V[:,2]+=.05*fb(np.c_[V[:,:2]*1.1,V[:,0]*0+seed],1.,3,seed+3)*np.clip((V[:,2]-roof)/.3,0,1)   # parapet mud never finishes level
    loc=(org[0],org[1],z0); ob=g.mesh(name,fin(V),F,At,mat or clay,loc=loc,rz=th); ob.color=(*(tint or TINT[seed%8]),1.); st=[];wd=[]; HOUSES.append((name,loc,th,w,d,roof,seed))
    if detail:
        if quo[0]: quoins(0,0,top-.15,seed+1,-1,st,.002,every=.3)
        if quo[1]: quoins(w,0,top-.15,seed+2,1,st,.002,every=.3)
        for zb in bands: band(.3,w-.3,zb,.17,seed+int(zb*10),st,.002)
        for i,q in enumerate(o): dress_opening(q,seed*3+i,st,wd,q[4][0]=='d')
        poles(.35,w-.3,pz,seed+9,wd)
        if name in LOWROOF or seed%3==0: V,F,At=g3.eave(.02,w-.02,roof+(.0 if name in LOWROOF else -.02),seed*5); g.mesh(name+'_ev',fin(V),F,At,reed,loc=loc,rz=th)
        for i,q in enumerate(o):                      # lived in: a curtain drawn half across, a jar on the sill
            u=np.random.default_rng(seed*17+i).random()
            if q[4][0]=='w' and q[2]>.9 and u<.45: V,F,At=g2.cloth(q[2]*(.3+.5*u),q[3]*.96,seed+i,.02,.011); g.mesh(name+'_cu',fin(V+[q[0]+.05,.36,q[1]+q[3]]),F,At,(cloth,clothr)[(seed+i)%3==0],loc=loc,rz=th)
            elif q[4][0]=='w' and q[2]>.9 and u<.8 and not PUM: J_=g.cached('jug',lambda:g.jug(3,.29)); V=g.rotz(J_[0]*(1.0+.3*u),u*9)+[q[0]+q[2]*(.25+.5*u),.22,q[1]+.005]; g.mesh(name+'_jg',fin(V),J_[1],J_[2],potp if i%2 else pot,loc=loc,rz=th)
        for sx in spouts:
            V,F,At=g.lathe([(.05,0),(.058,.02),(.055,.3),(.062,.6),(.066,.63),(.054,.63),(.045,.3),(.04,.0)],28,.03,seed+3,60); V=g.rot(V,'x',1.76)*[1,.8,1]; g.mesh(name+'_sp',g.rotz(fin(V+[sx,.18,roof+.03]),th),F,At,pot,loc=loc)
        if st: V,F,At=g.join(st); g.mesh(name+'_st',fin(V),F,At,tuff,loc=loc,rz=th)
        if wd: V,F,At=g.join(wd); g.mesh(name+'_wd',fin(V),F,At,woodg,loc=loc,rz=th)
    return ob
# ================================================================== WEST HOUSE
M_pave=M.paving(ASH)
HERO=(-1.0,1.0,3.54,4.95)
def west_outside():
    """whole south front, seen from the square; the big window is cut straight into it"""
    W=[(-5.6,3.65,.95,1.2,'w'),(-4.35,3.65,.95,1.2,'w'),(-3.1,3.65,.85,1.2,'w')]; Wg=[(-5.2,1.5,.5,.5,'w'),(-3.2,1.45,.5,.55,'w')]; Cg=[(-1.25,1.5,.5,.5,'w'),(.55,1.45,.55,.5,'wl')]; Cu=[(-1.,3.6,2.,1.35,'wa')]
    Eg=[(3.0,.06,.95,1.85,'da'),(4.35,1.3,.7,.6,'w')]; Eu=[(2.5,3.65,.8,1.1,'w'),(3.6,3.6,1.45,1.2,'w')]; Et=[(3.05,6.95,1.5,1.2,'wa'),(2.2,7.05,.5,.75,'w'),(4.85,7.05,.5,.75,'w')]
    D=2.6; grp=((-6.2,-1.9,-.6,6.5,W,Wg,(-4.7,)),(-1.9,1.9,0.,6.5,Cu,Cg,(1.35,)),(1.9,5.7,.5,9.3,Eu+Et,Eg,(4.95,)))
    add=[(-6.2,-1.9,-.6,D,-.9,6.5),(-1.95,1.95,0,D,-.9,6.5),(1.9,5.7,.5,D,-.9,9.3),(1.7,2.1,.52,D,-.9,6.5)]; proxy('west',-6.1,1.9,D-.05,7.4,-.9,6.45,(0,0,0),0,clay); proxy('west3',1.95,5.6,D-.05,7.4,-.9,9.25,(0,0,0),0,clay)
    sub=[(-5.86,-2.24,-.26,D-.3,6.1,8),(-1.56,1.6,.34,D-.3,6.1,8),(2.24,5.36,.84,D-.3,8.9,11),(-1.7,1.7,.45,D-.1,2.8,5.6)]
    for x0,x1,y,t,U,Lw,sp in grp:
        for x,z,w,h,k in U+Lw: sub+=[(x,x+w,y-1,y+.5,z,z+h),(max(x0+.35,x-.3),min(x1-.35,x+w+.3),y+.45,min(2.3,y+1.9),z-.25 if z>.5 else z,z+h+.2)]
    V,F,At=g.wall('west',add,sub,lod('west',.03),2,amp=1.05,sag=0.,soft=3,chip=1.5); At=dict(At); V=V.copy(); fin=lambda V:g2.warp(V,3,amp=.8); dm=np.zeros(len(V),np.float32); rn=dm.copy()
    for x0,x1,y,t,U,Lw,sp in grp:
        m=(V[:,0]>x0-.05)&(V[:,0]<=x1); a_=stains(V[m]-[0,y,0],U+Lw,sp,t-.4,int(7+x0),poles_z=t-.62); dm[m]=a_['damp'];rn[m]=a_['run']
    js=((np.abs(V[:,0]+1.9)<.07)&(V[:,1]<-.03))|((np.abs(V[:,0]-1.9)<.07)&(V[:,1]>.03)&(V[:,1]<.47)); dm=np.maximum(dm,.9*js).astype(np.float32); At['damp']=dm;At['run']=rn; tt=np.where(V[:,0]>1.9,9.3,6.5); fy=np.where(V[:,0]<-1.9,-.6,np.where(V[:,0]>1.9,.5,0.)); At['loss']=g3.loss(V,At['edge'],3,tt-.4,amt=.04 if QUAKE else 0.); At['inn']=((V[:,1]>fy+.40)&(V[:,2]<tt-.45)).astype(np.float32); At['cap']=np.clip((V[:,2]-tt+.14)/.08,0,1).astype(np.float32); V-=g.normals(V,F)*(.030*g.sstep(-.02,.06,At['loss'])*(V[:,1]<D-.1))[:,None]; V[:,2]+=.06*fb(np.c_[V[:,:2]*1.1,V[:,0]*0],1.,3,5)*np.clip((V[:,2]-tt+.4)/.3,0,1); ob=g.mesh('west',fin(V),F,At,clay); ob.color=(1.04,1.0,.93,1); st=[];wd=[]
    for x0,x1,y,t,U,Lw,sp in grp:
        band(x0+.3,x1-.02,2.5,.24,int(x0*7+115),st,.010,face=y)
        if t>8: band(x0+.02,x1-.02,5.72,.22,int(x0*7+147),st,.010,face=y)
        for i,q in enumerate(U+Lw): dress_opening(q,700+i+int(y*10)*7,st,wd,q[4][0]=='d',True,face=y)
        poles(x0+.4,x1-.3,t-.62,int(x0*10+800),wd,face=y)
        for sx in sp: V,F,At=g.lathe([(.05,0),(.058,.02),(.055,.3),(.062,.6),(.066,.63),(.054,.63),(.045,.3),(.04,.0)],28,.03,5,60); g.mesh('sp',fin(g.rot(V,'x',1.76)+[sx,y+.18,t-.38]),F,At,pot)
    for x,y,sd,t,sg in((-6.2,-.6,-1,6.3,3),(-1.9,-.6,1,6.3,4),(5.7,.5,1,9.1,6),(1.9,.5,-1,9.1,8)): quoins(x,0 if sg<8 else 6.6,t,sg+300,sd,st,.006,face=y,every=.42,short=((1.2,2.2),(3.5,5.1),(6.8,8.3)))
    wd+=[part(g2.log((.335,.17,3.58),(.345,.17,4.98),.1,631,.6))]
    V,F,At=g.join(st); g.mesh('west_st',fin(V),F,At,ashl); V,F,At=g.join(wd); g.mesh('west_wd',fin(V),F,At,woodg); [HOUSES.append(('west',(x0,y,0.),0.,x1-x0,2.6,6.,3)) for x0,x1,y in((-6.2,-1.9,-.6),(-1.9,1.9,0.),(1.9,5.7,.5))]
    for x0,x1,y,z,s_ in((-6.15,-1.95,-.6,6.1,71),(-1.85,1.85,0.,6.1,72),(1.95,5.65,.5,8.9,73)): V,F,At=g3.eave(x0,x1,z,s_,y); g.mesh('west_ev',fin(V),F,At,reed)
    for x0,z,w_,l_,y,m_ in((3.7,4.78,.5,1.12,.86,cloth),(-4.3,4.83,.42,1.1,-.24,clothr),(-.93,4.93,.55,1.28,.40,cloth)): V,F,At=g2.cloth(w_,l_,int(x0*9)+60,.02,.011); g.mesh('west_cu',fin(V+[x0,y,z]),F,At,m_)
def litter(V):
    """crumbs of plaster, grit and straw, thick along the wall foot, thin on the floor"""
    r=np.random.default_rng(91); n=2600; s_=r.integers(0,3,n); d_=r.gamma(1.1,.085,n); t_=r.random(n); q=np.where((s_==0)[:,None],np.c_[-2.6+d_,.6+t_*4.6],np.where((s_==1)[:,None],np.c_[1.95-d_,.6+t_*4.6],np.c_[-2.6+t_*4.55,5.2-d_])); q=np.r_[q,np.c_[r.uniform(-2.5,1.9,900),r.uniform(.6,5.1,900)]]; from scipy.spatial import cKDTree; z=V[cKDTree(V[:,:2]).query(q)[1],2]; sz=np.clip(r.lognormal(-5.35,.62,len(q)),.0018,.020)
    pm=M.stone('crumbp',['#cbbd9f','#a8926a','#dccfb5'],sc=3.); rm=M.stone('crumbs',['#6b5c49','#8d7b61','#574c3f'],sc=3.); pr=lambda m,o:[g.mesh(f'cr{o}{i}',*g.rock(o+i,3,.7,.2),m,loc=(0,0,-70)) for i in range(4)]; k=r.random(len(q))<.6; P=np.c_[q,z+sz*.22]
    g.scatter('crumbp',P[k],sz[k],r.uniform(-3,3,(k.sum(),3)),pr(pm,300),1); g.scatter('crumbs',P[~k],sz[~k],r.uniform(-3,3,((~k).sum(),3)),pr(rm,340),2); m=260; q=q[r.integers(0,2600,m)]+r.normal(0,.03,(m,2)); z=V[cKDTree(V[:,:2]).query(q)[1],2]+.0025; a_=r.uniform(0,6.28,m); l_=r.uniform(.012,.075,m)[:,None]; S_=g2.sticks(np.c_[q,z],np.c_[q+np.c_[np.cos(a_),np.sin(a_)]*l_,z+r.uniform(0,.004,m)],.0009,92,4,.05); g.mesh('floorstraw',*S_,straw)
def west_inside():
    """the upstairs room. LOCKED: window opening, sill, camera"""
    if TOWN:
        add=[(-6.2,-1.9,-.6,2.6,-.9,6.5),(-1.95,1.95,0,2.6,-.9,6.5),(1.9,5.7,.5,2.6,-.9,9.3)]; V,F,At=g.wall('west',add,[(-2.9,2.25,.04,9,2.45,6.05),(-1.9,1.9,-.5,.6,2.72,5.78)],.1,2,sag=0.); g.mesh('west',V,F,At,clay); proxy('west3',2.35,5.6,2.55,7.4,-.9,9.25,(0,0,0),0,clay)
    RM=a.cam=='room'; vx=.02 if RM else .035
    sub=[(-2.6,1.95,.5,5.2,2.68,5.76),(-1.9,1.9,-.5,.6,2.72,5.78),(-.95,.12,5.1,5.8,2.68,4.62),(1.8,2.28,3.62,4.30,3.74,4.44)]; V,F,At=g.wall('shell',[(-2.95,2.3,.02,5.55,2.4,6.1)],sub,vx,8,amp=1.5,soft=5,sag=0.); w_=(np.abs(V[:,0]+2.6)<.06)|(np.abs(V[:,0]-1.95)<.06)|(np.abs(V[:,1]-5.2)<.06); 
    p=V*[1,1,1.5]; V=V+np.where(((V[:,0]+2.6<.06)|(V[:,0]-1.95>-.06))[:,None],[[1.,0,0]],[[0,1.,0]])*(w_*(.030*fb(p,.8,2,4)+.014*fb(p,2.6,3,5)))[:,None]; At=dict(At); At['damp']=(.5*np.clip(1-(V[:,2]-2.8)/.35,0,1)*(V[:,2]>2.7)).astype(np.float32); g.mesh('shell',V,F,At,lime)
    V,F,At=g.wall('herowall3',[(-1.93,1.93,0,.5,2.7,5.8)],[(-1.0,1.0,-1,1,3.5,4.95)],.0125,6,amp=1.15,soft=7,sag=0.); c=V[F].mean(1); x,z=V[:,0],V[:,2]; k=np.clip((V[:,1]-.40)/.06,0,1); q=np.c_[x,x*0,z]
    lx=x+.05*fb(q,3.,3,31); lz=z+.022*fb(q,4.,3,32); d=np.maximum(np.maximum(-1.27-lx,lx-1.275),np.maximum(4.965-lz,lz-5.12)); lip=.030*np.exp(-(np.maximum(d,0)/.07)**2)*g.sstep(-.012,.004,d)-.05*g.sstep(-.004,-.016,d)
    sl=np.exp(-(np.clip(3.60-z,0,9)/.05)**2)*(z<3.62)*(np.abs(x)<1.1)*.02
    V=V+np.c_[x*0,k*(.026*fb(q*[1,1,1.5],.9,2,14)+.013*fb(q*[1,1,1.7],2.7,3,15)+lip+sl),x*0]
    ob=g.mesh('herowall',V,F,At,clay); ob.data.materials.append(limew if CR else lime); ob.data.polygons.foreach_set('material_index',(c[:,1]>.03).astype(np.int32)); ob.color=(1.04,1.,.93,1)
    wd=[]; f2=lambda q,face=.5:(q[0],q[1],{**q[2],'pl':(np.clip(1-(q[0][:,1]-face)/.02,0,1)*(q[0][:,1]>face-.05)*(q[0][:,2]>4.98)*.9).astype(np.float32)})
    wd+=[f2(g2.log((-1.36,.402,5.045),(1.285,.404,5.036),.182,611,.72,.05,12,.92,0)),g2.log((-1.35,.03,5.05),(1.4,.03,5.05),.2,612,.7,.05,10),g2.log((-1.3,.22,5.035),(1.3,.22,5.035),.18,613,.7,.04,10)]
    for x in(-.962,.962): wd.append(g2.log((x,.24,3.56),(x*.997,.24,4.98),.092,620+int(x*3),.8,.05,10,1.3))
    wd+=[g2.log((.335,.24,3.58),(.345,.243,4.97),.098,631,.75,.06,12,1.1),g2.log((-1.,.24,4.935),(1.,.24,4.93),.085,632,.7,.05,10),g2.log((-1.,.24,3.622),(1.,.24,3.62),.075,633,.7,.05,10)]
    V,F,At=g.cached('sill5',lambda:g.rbox((2.05,.60,.11),.022,46,31,.009,5)); V=V.copy(); V[:,2]-=.012*np.clip(fb(V+3,2.2,3,4),0,1)*(V[:,2]>0)+.010*np.exp(-((V[:,0]+.3)/.5)**2)*np.clip((V[:,1]-.1)/.18,0,1)*(V[:,2]>0); V=V-np.clip(fb(V+9,13,3,5)[:,None]-.22,0,1)*[0,.020,.016]*np.where(V[:,1:2]>.25,1.,0.)*np.where(V[:,2:3]>0,1.,0.)
    At=dict(At); At['rnd']=np.full(len(V),.4,np.float32); g.mesh('sill',V+[0,.228,3.561],F,At,sillm)
    # ceiling: round poles, a layer of reeds, mud; floor; back room open to the sky
    for i,x in enumerate(np.arange(-2.3,1.9,.52)): wd.append(g2.log((x,.4,5.58),(x+.05*math.sin(i*4),5.35,5.57),.15+.02*math.sin(i*7),1000+i,.15,.12,8))
    V,F,At=g2.reedmat(4.8,5.0,5,.004,.012,.03); g.mesh('reeds',V+[-2.7,.4,5.70],F,At,straw)
    V,F,At=g.paving((-2.7,2.05,.4,9.),.016 if RM else .04,lambda q:q[:,0]>-9,lambda q:q[:,0]*0+2.8,17); V=V.copy(); At=dict(At); fx=V*[1,1,0]; dw=np.minimum(np.minimum(V[:,0]+2.6,1.95-V[:,0]),np.where(V[:,1]<5.35,np.where((V[:,0]>-.95)&(V[:,0]<.12),.5,5.2-V[:,1]),.5)); dw=np.maximum(dw,0)
    path=np.exp(-((V[:,0]+.42-.12*np.sin(V[:,1]*1.3))/.55)**2); fil=.0015+.0085*fb(fx,.75,4,31)+.0028*fb(fx,3.3,4,32)+.0011*fb(fx,17.,4,33)+(.030*np.exp(-dw/.055)+.010*np.exp(-dw/.20))*(.6+.9*np.clip(fb(fx,1.6,3,34)+.35,0,1))-.0025*path; hh=(V[:,2]-2.8)*.42; At['stone']=(At['stone']*np.clip((hh-fil)/.0035,0,1)).astype(np.float32); At['damp']=(.5*np.exp(-dw/.12)).astype(np.float32); V[:,2]=2.8+np.maximum(hh,fil); g.mesh('room_floor',V,F,At,M_floor)
    if RM: litter(V)
    if RM:
        for x in(-.93,.10): wd.append(f3(g2.log((x,5.25,2.78),(x+.01,5.25,4.66),.13,1500+int(x*10),.45,.02,10,1.,0),5.2))
        q_=f3(g2.log((-1.22,5.235,4.70),(.42,5.235,4.69),.15,1510,.6,.03,10,.9,0),5.2); q_[2]['pl']=q_[2]['pl']*.72; wd+=[q_]
        V,F,At=g.wall('back',[(-2.95,2.3,5.5,9.2,2.4,6.1)],[(-2.6,1.95,5.3,8.8,2.68,5.7),(-1.1,.5,7.1,7.9,5.5,7)],.04,18,amp=1.4,sag=0.); g.mesh('back',V,F,At,lime)
        V,F,At=g.cached('shelf3',lambda:g.rbox((1.35,.27,.042),.005,60,71,.004)); g.mesh('shelf',g.rotz(V,math.pi/2)+[-2.475,3.05,4.13],F,At,shelfm)
        for y in(2.55,3.55): wd.append(f3x(g2.log((-2.72,y,4.07),(-2.40,y+.01,4.075),.065,1520+int(y*10),.2,.1,8)))
        for i,x in enumerate((.55,.80,1.04,1.31,1.56)): V,F,At=g2.log((x,5.30,4.40+.008*math.sin(i*5)),(x+.012*math.sin(i*3),4.985,4.452+.01*math.sin(i*5)),.036,1530+i,.0,.2,7); wd.append((V,F,{**At,'pl':np.zeros(len(V),np.float32),'endg':np.ones(len(V),np.float32)}))
        L=[g2.log((.38,5.215,4.40),(1.74,5.215,4.405),.075,1540,.85,.05,8,1.4)]; wd+=[f3(q,5.2) for q in L]
    V,F,At=g.join(wd); g.mesh('room_wood',V,F,At,woodi)
f3=lambda q,face:(q[0],q[1],{**q[2],'pl':(np.clip(1-(face-q[0][:,1])/.018,0,1)).astype(np.float32)*.95})
f3x=lambda q:(q[0],q[1],{**q[2],'pl':(np.clip(1-(q[0][:,0]+2.6)/.018,0,1)).astype(np.float32)*.95})
M_floor=M.paving(0.,.80,'paveroom'); shelfm=M.wood('shelfwood','#3a281a','#6d5136',.86,dcol=('#b9ab92','#ddd2bb'),ring=(-2.47,2.92,.066,-9.))
def put(m,mat,loc,rz=0.,s=1.,tilt=0.,nm='p',made={}):
    k=(id(m[0]),mat.name)
    if k in made: ob=bpy.data.objects.new(nm,made[k]); S.collection.objects.link(ob)
    else: ob=g.mesh(nm,*m,mat); made[k]=ob.data
    ob.location=loc; ob.rotation_euler=(tilt,0,rz); ob.scale=(s,s,s); return ob
def room_props():
    w=g.mesh
    if a.cam=='room' or TODAY: return
    P2=g.cached('pith2',lambda:g.pithos(.78,8,3)); B1=g.cached('bask1',lambda:g.basket(.25,.3,2)); put(P2,pot,(-1.30,.90,2.97),2.2,1.,nm='roomjar'); put(B1,straw,(1.42,.8,3.28),1.2,.9); q=g.rbox((.9,.42,.46),.05,16,55,.015); w('bench',q[0]+[1.5,.78,3.03],q[1],q[2],lime)
    r=np.random.default_rng(12)
    if not PACK:
        for i,(x,y,z,t) in enumerate(((.60,.40,.012,.0),(.695,.435,.012,.0),(.66,.345,.012,.0),(.65,.385,.036,.12),(.79,.385,.012,.0),(.775,.47,.043,1.25),(.49,.46,.012,.0))): put(g.loomweight(20+i,.043+.004*r.random()),lead,(x,y,3.618+z),r.uniform(0,6),1.,t,'lw')
    peg=g2.log((-1.47,.62,4.635),(-1.47,.36,4.60),.028,1201,0.,-.1,7); w('peg',*peg,woodp)
    t=np.linspace(0,2*np.pi*5.2,84); u=t/t[-1]; k=1+.10*np.sin(t*.37)+.05*np.sin(t*.9); ro=g2.cached_rope=g.cached(('coil',3),lambda:g2.rope(np.c_[-1.47+.092*k*np.sin(t)*np.where(np.cos(t)>0,.62,1.)+.012*np.sin(t*.21),.535+.030*u+.008*np.sin(1.7*t),4.455+.172*k*np.cos(t)-.02*u],.0082,61,None,2600)); w('coil',*ro,cord)
    c=np.linspace(0,2*np.pi*3,30); ro=g.cached(('coiltie',3),lambda:g2.rope(np.c_[-1.565+.030*np.cos(c),.55+.034*np.sin(c),4.42+.006*c/2-.0*c],.0062,64,None,300)); w('tie',*ro,cord)
    if (a.jug=='on') or (a.jug=='auto' and a.state in('quake','pumice')): J=g.cached('jug',lambda:g.jug(3,.29)); put(J,potp,(-.375,.42,3.612),2.6,nm='jug')
n_=lambda x,y:(x,y,float(G(x,y)))
def props():
    P1=g.cached('pith1',lambda:g.pithos(1.18,3)); P2=g.cached('pith2',lambda:g.pithos(.78,8,3)); B1=g.cached('bask1',lambda:g.basket(.25,.3,2)); B2=g.cached('bask2',lambda:g.basket(.2,.2,5)); Mo=g.cached('mort',lambda:g.mortar()); small=g.cached('smalljar',lambda:g.pithos(.46,14,2)); w=g.mesh; n=n_
    put(P1,pot,n(-3.9,-1.05),.3); put(P2,pot,n(-3.25,-.95),1.9); put(small,pot,n(-3.5,-1.5),.9); put(P1,pot,n(-4.65,-1.15),2.1,.9); put(P2,pot,n(-.95,-.42),1.1); put(small,pot,n(-.62,-.72),.4); put(Mo,lava,n(1.62,-.34),0); put(B2,straw,n(2.5,.12),.7); put(B1,straw,n(-5.35,-1.15),.7)
    put(P1,pot,n(*E(9.6,.62)),1.3,.93); put(P2,pot,n(*E(10.35,.5)),.2,.95); put(B1,straw,n(*E(8.7,.45)),0); put(Mo,lava,n(*W(6.0,.35)),0,1.15); put(P2,pot,n(*W(5.35,.05)),2.); put(small,pot,n(*W(4.35,.5)),2.2,1.1)
    
    for t,o,m_,mt,rz_,s_ in((5.55,.80,P1,pot,.6,.80),(4.90,.96,P2,pot,2.4,.92),(4.98,.50,small,pot,1.2,1.),(6.15,.93,B1,straw,1.,1.),(11.6,.86,P2,pot,2.9,1.05),(12.2,.95,P1,pot,1.,.8),(11.3,.52,B2,straw,1.,1.1),(9.3,-.80,small,pot,.3,1.15)): x,y=AX(t,o); put(m_,mt,n(x,y),rz_,s_)
    for (x,y),t,l in((AX(7.0,1.05),-86,1.2),(W(8.6,.35),125.4,1.5),((.25,-.28),0,1.25)): q=g.rbox((l,.4,.4),.05,16,int(l*100),.02); w('sbench',q[0]+[0,0,.17],q[1],q[2],lava,loc=n(x,y),rz=rad(t))
    for (x,y),z,s in((E(12.6,-1.0),2.83,1.),(E(12.1,-1.35),2.83,.8),(W(1.3,-1.0),2.83,.9)): put(P2,pot,(x,y,z),1.,s)
    # life: awning over the jars, reeds drying, brooms, mats, stacked jars, cloth in a doorway
    def awning(x0,wd_,y0,ln,z0,z1,seed,cl=None):
        P=[g2.log((x,y0-ln+.05,-.05),(x+.03,y0-ln+.08,z1+.03),.07,seed+i,0.,.15) for i,x in enumerate((x0+.12,x0+wd_-.1))]+[g2.log((x0-.15,y0-ln+.09,z1),(x0+wd_+.12,y0-ln+.09,z1+.02),.06,seed+5,0.,.1),g2.log((x0-.1,y0-.05,z0),(x0+wd_+.1,y0-.05,z0),.055,seed+6)]+[g2.log((x0+wd_*u,y0+.02,z0+.04),(x0+wd_*u+.03,y0-ln-.12,z1+.045),.04,seed+7+int(u*9)) for u in(.02,.35,.68,.98)]
        V,F,At=g.join(P); w('awn',V,F,At,woodp); V,F,At=g2.reedmat(wd_,ln+.15,seed,.05,.008,.0165,lambda x,y:z0+.08+(z1-z0)*(1-y/ln)*1.); V[:,1]+=y0-ln-.1; V[:,0]+=x0; w('mat',V,F,At,reed)
    awning(-5.75,2.95,-.62,2.0,2.36,2.02,2100)
    lean=lambda m,mat,x,y,rz,t,z=0.: w('lean',g.rotz(g.rot(m[0],'x',-t),rz)+[x,y,float(G(x,y))+z],m[1],m[2],mat)
    b1=g.cached('bun1',lambda:g2.bundle(1.95,.10,170,1)); b2=g.cached('bun2',lambda:g2.bundle(1.6,.12,170,2)); br=g.cached('brm',lambda:g2.broom(1.3,3))
    lean(b1,reed,5.32,-.02,0.,.20); lean(b2,reed,5.02,.02,.3,.2); lean(br,reed,4.12,.16,.4,.22); lean(b2,reed,-6.0,-1.05,0.,.2)
    x,y=AX(2.2,-.80); lean(b2,reed,x,y,rad(94),.2) ; x,y=AX(6.9,.66); lean(br,reed,x,y,rad(-86),.24)
    mills=M.stone('millstone',['#857a68','#978b76','#a2957e'],0.,sc=1.4)
    # an old millstone reused as paving, worn hollow, and two broken ones
    for (x,y),R_,sd in((AX(3.5,.10) if a.cam=='street' else (.9,-6.4),.36,5),((-1.6,-4.9),.33,6),(AX(7.8,-.2),.36,7)): V,F,At=g.lathe([(.055,-.1),(.06,.0),(.085,.018),(.5*R_,.004),(.9*R_,.022),(1.*R_,.008),(1.02*R_,-.1)],72,.02,sd,60); V[:,:2]*=1+.05*fb(np.c_[V[:,:2]*3,V[:,0]*0],1.,2,sd)[:,None]; At={**At,'edge':np.zeros(len(V),np.float32)}; w('mill',g.rot(V,'x',.012)+[0,0,.022],F,At,mills,loc=n(x,y))
    ld=g.cached('ladder3',lambda:g3.ladder(3.3,.42,9)); x,y=W(6.6,.62); lean(ld,woodg,x,y,rad(125.4),.17); x,y=E(5.0,.95); lean(ld,woodg,x,y,rad(-104.4),.2)
    for (x,y),R_,sd in((W(3.9,1.25),.62,3),(E(3.2,1.3),.55,4)):          # clay and straw for the next coat, trodden wet, with a wooden trough
        hf=lambda q:G(q[:,0],q[:,1])-.03+g3.moundz(q,x,y,R_,.34,sd); V,F,At=g.hfield((x-R_*1.2,x+R_*1.2,y-R_*1.2,y+R_*1.2),.018,hf,lambda q,z:g3.moundz(q,x,y,R_,.34,sd)>.006); w('mud',V,F,{'edge':np.zeros(len(V),np.float32)},claym).color=(.72,.66,.58,1); r_=np.random.default_rng(sd); m_=420; c=np.c_[r_.normal(x,R_*.55,m_),r_.normal(y,R_*.55,m_)]; zz=np.maximum(hf(c),G(c[:,0],c[:,1]))+.012; a_=r_.uniform(0,6.28,m_); l_=r_.uniform(.04,.16,m_)[:,None]; V,F,At=g2.sticks(np.c_[c,zz],np.c_[c+np.c_[np.cos(a_),np.sin(a_)]*l_,zz+r_.normal(.006,.012,m_)],.0016,sd,4,.05); w('mudstraw',V,F,At,straw)
        t_=g.wall('trough',[(-.42,.42,-.19,.19,0,.21)],[(-.36,.36,-.145,.145,.05,1)],.012,33,amp=.35,soft=2,sag=.02); w('trough',t_[0],t_[1],{'tc':t_[0].astype(np.float32),'rnd':np.full(len(t_[0]),.3,np.float32)},woodp,loc=n(x+R_*1.25,y-.25),rz=.5+sd)
    P=[]; r_=np.random.default_rng(77)
    for i in range(34): u=i%7; v=i//7; P.append(g2.log((-.35+r_.normal(0,.05),u*.075+(v%2)*.035,.035+v*.062),(.45+r_.normal(0,.09),u*.075+(v%2)*.035+r_.normal(0,.02),.035+v*.062+r_.normal(0,.01)),r_.uniform(.045,.08),3000+i,0.,.2,5))
    fw=g.join(P)
    for (x,y),t in((W(2.3,.12),35.4),(E(6.4,.08),165.6)): w('fire',g.rotz(fw[0],rad(t)),fw[1],fw[2],woodp,loc=n(x,y))
    x,y=AX(5.55,1.62); V,F,At=g2.cloth(.92,1.45,5); w('dcloth',g.rotz(V,rad(-86))+[x,y,float(G(x,y))+1.86],F,At,cloth); x,y=AX(1.70,-1.22); V,F,At=g2.cloth(.60,1.66,8,.016,.045); V[:,1]-=.14*np.clip(-V[:,2]/1.6,0,1)**2; w('dcloth2',g.rotz(V,rad(94))+[x,y,float(G(x,y))+1.87],F,At,clothr)
M_pave=M.paving(ASH)
(west_inside if INSIDE else west_outside)() if not SMALL else None
room_props() if not SMALL else None
if TOWN: exec(compile(open(os.path.join(HERE,'town.py')).read(),'town.py','exec'),globals())
if SMALL: import rooms; rooms.build(a.cam,S,dict(lime=lime,wood=woodi,pot=pot,straw=straw,reed=reed,cord=cord,cloth=cloth,sill=sillm,lava=lava,floor=M_floor,potp=potp))
if PACK: import rooms; rooms.packed(S,dict(lime=lime,wood=woodi))
# ------------------------------------------------------------------ world and sun
SETL={o.name for o in bpy.data.objects}
SHOOT=compile(open(os.path.join(HERE,'shoot.py')).read(),'shoot.py','exec'); exec(SHOOT,globals())
for job in [j.split(',') for j in a.batch.split(';') if j.strip()]:
    for o in [o for o in bpy.data.objects if o.name not in SETL and o.type in('LIGHT','CAMERA') or o.name not in SETL and o.name.startswith(('lampbowl','lampoil','wick','flame'))]: bpy.data.objects.remove(o)
    a.out=job[0].strip(); a.light=job[1]; L=LS[a.light]; VIEW=job[2] if len(job)>2 and job[2] else VIEW
    if len(job)>6 and job[6]=='thin': a.thinash=True; bpy.data.objects['sill'].data.materials[0]=M.stone('sillthin',['#7d6f5b','#8b7c66'],.62,sc=1.6,ring=(-.165,.42,.0585,-.31))
    if len(job)>5: a.w,a.h,a.spp=map(int,job[3:6])
    exec(SHOOT,globals())

"""Materials. Every surface ends in an aerial-haze mix so distance reads without a noisy volume."""
import bpy, os
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=os.path.join(HERE,'tex')
def lin(h):
    if not isinstance(h,str): return tuple(h)+(1.,)*(4-len(h))
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1.,)
def img(n,color=False):
    f=n+'.png'; i=bpy.data.images.get(f) or bpy.data.images.load(os.path.join(TEX,f)); i.colorspace_settings.name='Non-Color'; return i
class NB:
    def __init__(s,name,world=False):
        s.m=bpy.data.worlds.new(name) if world else bpy.data.materials.new(name)
        try: s.m.use_nodes=True
        except Exception: pass
        s.t=s.m.node_tree; s.t.nodes.clear()
    def set(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        elif isinstance(v,str): sock.default_value=lin(v)
        else: sock.default_value=v
    def n(s,ty,out=0,props=None,**k):
        x=s.t.nodes.new('ShaderNode'+ty)
        for a,b in (props or {}).items(): setattr(x,a,b)
        for a,b in k.items():
            key=int(a[1:]) if a[0]=='i' and a[1:].isdigit() else a.replace('_',' '); s.set(x.inputs[key],b)
        return x.outputs[out]
    def math(s,op,a,b=0.,c=0.,clamp=False): return s.n('Math',props={'operation':op,'use_clamp':clamp},i0=a,i1=b,i2=c)
    def add(s,a,b): return s.math('ADD',a,b)
    def mul(s,a,b): return s.math('MULTIPLY',a,b)
    def sub(s,a,b): return s.math('SUBTRACT',a,b)
    def mix(s,f,a,b,mode='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode; s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def ss(s,v,a,b,lo=0.,hi=1.): return s.n('MapRange',props={'interpolation_type':'SMOOTHSTEP'},i0=v,i1=a,i2=b,i3=lo,i4=hi)
    def vec(s,op,a,b): return s.n('VectorMath',props={'operation':op},i0=a,i1=b)
    def dot(s,a,b):
        x=s.t.nodes.new('ShaderNodeVectorMath'); x.operation='DOT_PRODUCT'; s.set(x.inputs[0],a); s.set(x.inputs[1],b); return x.outputs['Value']
    def noise(s,v,sc,det=4.,rough=.55,dist=0.): return s.n('TexNoise',Vector=v,Scale=sc,Detail=det,Roughness=rough,Distortion=dist)
    def tex(s,name,v,sc,flat=False):
        if not flat and name[:4] in('pl_h','pl_a','clay','lime') and getattr(s,'turn',None) is not None: v=s.n('VectorRotate',props={'rotation_type':'Y_AXIS'},Vector=v,Angle=s.turn)
        return s.n('TexImage',props={'image':img(name),'projection':'FLAT' if flat else 'BOX','projection_blend':.25},Vector=s.vec('MULTIPLY',v,(sc,sc,sc)))
    def att(s,n,vec=False): return s.n('Attribute',out=1 if vec else 2,props={'attribute_name':n})
    def sep(s,v,i): return s.n('SeparateXYZ',out=i,i0=v)
    def bump(s,h,strength=1.,normal=None):
        k={'Strength':strength,'Distance':1.,'Height':h}
        if normal is not None:k['Normal']=normal
        return s.n('Bump',**k)
    def bsdf(s,col,rough=.9,normal=None,spec=.25,**k):
        d=dict(Base_Color=col,Roughness=rough,**k); d['Specular_IOR_Level']=spec
        if normal is not None:d['Normal']=normal
        return s.n('BsdfPrincipled',**d)
    def out(s,sh,cheap=None):
        if cheap:                       # bounce rays only need the average colour: skips the whole texture tree
            lp=s.n('LightPath'); q=s.n('BsdfDiffuse',Color=cheap); sh=s.n('MixShader',i0=lp,i1=q,i2=sh)
        g=s.t.nodes.new('ShaderNodeGroup'); g.node_tree=aerial(); s.t.links.new(sh,g.inputs[0]); o=s.t.nodes.new('ShaderNodeOutputMaterial'); s.t.links.new(g.outputs[0],o.inputs[0]); s.m.cycles.emission_sampling='NONE'; return s.m
def aerial():
    g=bpy.data.node_groups.get('AERIAL')
    if g: return g
    g=bpy.data.node_groups.new('AERIAL','ShaderNodeTree'); g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
    N=g.nodes;L=g.links; i=N.new('NodeGroupInput');o=N.new('NodeGroupOutput'); lp=N.new('ShaderNodeLightPath'); ge=N.new('ShaderNodeNewGeometry'); se=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Position'],se.inputs[0])
    dv=N.new('ShaderNodeMath');dv.operation='DIVIDE';dv.name='D'; cd=N.new('ShaderNodeCameraData'); L.new(cd.outputs['View Distance'],dv.inputs[0]); dv.inputs[1].default_value=2500
    pw=N.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[0].default_value=2.71828; ng=N.new('ShaderNodeMath');ng.operation='MULTIPLY';ng.inputs[1].default_value=-1;L.new(dv.outputs[0],ng.inputs[0]);L.new(ng.outputs[0],pw.inputs[1])
    om=N.new('ShaderNodeMath');om.operation='SUBTRACT';om.inputs[0].default_value=1;L.new(pw.outputs[0],om.inputs[1]); mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.use_clamp=True;L.new(om.outputs[0],mu.inputs[0]);L.new(lp.outputs['Is Camera Ray'],mu.inputs[1])
    e=N.new('ShaderNodeEmission');e.name='E'; mx=N.new('ShaderNodeMixShader'); L.new(mu.outputs[0],mx.inputs[0]);L.new(i.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]); return g
def set_haze(col,strength,D):
    g=aerial(); g.nodes['E'].inputs[0].default_value=col; g.nodes['E'].inputs[1].default_value=strength; g.nodes['D'].inputs[1].default_value=D
def objco(b): 
    rd=b.n('ObjectInfo',out=5); b.turn=b.mul(b.sub(rd,.5),.8); N=b.n('NewGeometry',out=3); far=lambda i:b.math('GREATER_THAN',b.sep(N,i),.72)      # opposite walls of one room must not mirror each other
    return b.vec('ADD',b.vec('ADD',b.n('TexCoord',out=3),b.vec('MULTIPLY',b.n('ObjectInfo',out=0),(3.7,2.3,0.))),b.n('CombineXYZ',i0=b.add(b.mul(rd,17.),b.mul(far(1),1.37)),i1=b.add(b.mul(rd,29.),b.mul(far(0),.91)),i2=b.add(b.mul(rd,11.),b.add(b.mul(far(1),.83),b.mul(far(0),1.21)))))
GRIME=1.
def grime(b,c,h,amt=1.,dust='#a8946f',dark='#46351f',near=.30):
    """what gathers where things meet: brown damp dirt up the foot of a wall and into corners, dust on ledges and against walls, black in the cracks between. Real distance to the next surface (ambient occlusion node), only for camera rays"""
    if GRIME*amt<=0: return c,h
    amt*=GRIME; P=b.n('NewGeometry',out=0); up=b.ss(b.sep(b.n('NewGeometry',out=1),2),.45,.9); n=b.noise(P,4.3,6.,.65); f=b.noise(P,31.,5.,.65); n=b.add(b.mul(b.sub(n,.5),1.1),b.mul(b.sub(f,.5),.5))
    ao=b.n('AmbientOcclusion',out=1,props={'samples':3},Distance=near); fine=b.n('AmbientOcclusion',out=1,props={'samples':3},Distance=.035)
    d=b.ss(b.add(ao,b.mul(n,.55)),.90,.40); c=b.mix(b.mul(b.mul(d,b.sub(1.,up)),.62*amt),c,dark); c=b.mix(b.mul(b.mul(b.ss(b.add(ao,b.mul(n,.8)),.97,.55),up),.72*amt),c,b.mix(f,dust,'#c9b793')); c=b.mix(b.mul(b.ss(fine,.72,.25),.62*amt),c,'#241a10')
    # specks and splashes of every size
    sp=b.ss(b.noise(P,85.,3.,.7),.70,.76); c=b.mix(b.mul(b.mul(sp,b.ss(n,-.1,.35)),.45*amt),c,'#5a452c'); return c,b.add(h,b.mul(b.mul(d,f),.0012*amt))
def tide(b,c,co,amt=.4,top=None):
    """old water marks: faint brown patches with a darker, crisp dried rim"""
    t=b.add(b.noise(b.vec('MULTIPLY',b.vec('ADD',co,(5.,3.,8.)),(1.,1.,.62)),.85,5.,.52,.3),0.); w=b.ss(t,.560,.572); rim=b.mul(w,b.ss(t,.600,.572)); m=b.ss(b.noise(co,.42,2.),.42,.58)
    if top is not None: m=b.math('MAXIMUM',b.mul(m,.6),top)
    c=b.mix(b.mul(b.mul(w,m),.30*amt),c,'#a08256'); return b.mix(b.mul(b.mul(rim,m),.62*amt),c,'#7d5f3a')
def ashmix(b,col,nrm_h,amount,co=None,ring=None,dcol=('#8f8a82','#bdb7ac')):
    """thin settled ash: only on faces that look up, thicker in hollows"""
    if amount<=0: return col,nrm_h
    ge=b.n('NewGeometry',out=0); up=b.ss(b.sep(b.n('NewGeometry',out=1),2),.55,.93); no=b.noise(ge,3.,5.); fi=b.noise(ge,70.,4.)
    f=b.mul(up,b.ss(b.add(no,b.mul(fi,.35)),.62-amount*.62,.95-amount*.55))
    if ring:                                  # where the jug stood: a clean disc, a smudge where it walked, a low ridge of ash round it
        x,y,rd,x2=ring; px=b.sep(ge,0); py=b.sep(ge,1); w=b.mul(b.sub(b.noise(ge,38.,3.),.5),.007); d=b.math('SQRT',b.add(b.math('POWER',b.sub(px,x),2.),b.math('POWER',b.sub(py,y),2.))); d=b.add(d,w)
        sm=b.mul(b.mul(b.ss(px,x2,x2+.03),b.ss(px,x+.01,x)),b.mul(b.ss(b.math('ABSOLUTE',b.sub(py,y)),rd*1.05,rd*.75),b.ss(b.noise(b.vec('MULTIPLY',ge,(4.,60.,1.)),1.,3.),.3,.55))); f=b.math('MAXIMUM',f,b.mul(up,.86)); f=b.mul(f,b.sub(1.,b.mul(b.ss(d,rd+.003,rd-.003),.95))); 
        if x2<-5: d2=b.math('SQRT',b.add(b.math('POWER',b.sub(px,x+.018),2.),b.math('POWER',b.sub(py,y+.40),2.))); f=b.mul(f,b.sub(1.,b.mul(b.ss(b.add(d2,w),.049,.044),.45)))     # an older, half dusted ring
        nrm_h=b.add(nrm_h,b.mul(b.ss(b.math('ABSOLUTE',b.sub(d,rd+.006)),.007,0.),.0016))
    c=b.mix(b.noise(ge,220.,2.),*dcol); return b.mix(b.mul(f,.93),col,c),b.add(nrm_h,b.mul(f,b.mul(fi,.0022)))
def grey(b,x,l,u): v=b.ss(x,.05,.95,l,u); return b.n('CombineColor',i0=v,i1=v,i2=v)
def crackmix(b,c,h,gap,pale,step,edgecol,core,amt=1.):
    """painted crack maps: gap, pale chipped lip, height step"""
    c=b.mix(b.mul(pale,.8*amt),c,edgecol); c=b.mix(b.mul(b.ss(gap,.15,.7),.93*amt),c,core); return c,b.add(b.sub(h,b.mul(gap,.006*amt)),b.add(b.mul(b.sub(step,.5),.009*amt),b.mul(pale,-.0012*amt)))
def clay(ash=0.,crack=0.,name='clay',tint='#D2BA90',cheap=None,ruin=0.):
    """yellowish straw clay. object colour = tint of the house; attributes: edge, damp (foot and streaks), run (pale lime runs)"""
    b=NB(name); co=objco(b); P=b.n('NewGeometry',out=0); oc=b.n('ObjectInfo',out=1)
    h1=b.tex('clay_h',co,1/3.); h2=b.tex('clay_h',b.vec('ADD',co,(.37,.81,.23)),1/1.07); a1=b.tex('clay_a',co,1/3.); a2=b.tex('clay_a',b.vec('ADD',co,(.37,.81,.23)),1/1.07); sw=b.tex('straw',co,1/2.); sw2=b.tex('straw',b.vec('ADD',co,(.71,.33,.57)),1/3.7); st=b.math('MAXIMUM',b.sep(sw,0),b.mul(b.sep(sw2,0),.9)); sl=b.sep(sw,1)
    big=b.noise(co,.35,4.); mid=b.noise(co,2.1,6.,.6); lift=b.noise(b.vec('MULTIPLY',co,(1.,1.,2.6)),.75,3.,.5,.4)
    c=b.mix(b.ss(big,.3,.7),'#bb9f74','#d6be95'); c=b.mix(b.mul(b.ss(mid,.45,.8),.45),c,'#ddcaa4')
    # plastered by hand in overlapping lifts, a different batch each time: each cell is a day's patch with its own tone
    vo=b.t.nodes.new('ShaderNodeTexVoronoi'); b.set(vo.inputs['Vector'],b.vec('ADD',b.vec('MULTIPLY',co,(.62,.62,.95)),b.vec('MULTIPLY',b.n('TexNoise',out=1,Vector=co,Scale=1.3,Detail=4.),(.55,.55,.55)))); vo.inputs['Scale'].default_value=1.; vr=b.sep(vo.outputs['Color'],0); c=b.mix(.75,c,grey(b,vr,.80,1.16),'MULTIPLY')
    rep=b.ss(b.noise(b.vec('ADD',co,(9.,4.,2.)),.62,3.,.5,.5),.615,.628); c=b.mix(b.mul(rep,.62),c,b.mix(b.sep(vo.outputs['Color'],1),'#c9b48d','#a98d68'))
    c=b.mix(1.,c,grey(b,a1,.72,1.26),'MULTIPLY'); c=b.mix(.6,c,grey(b,a2,.72,1.26),'MULTIPLY'); c=b.mix(1.,c,oc,'MULTIPLY')
    c=b.mix(b.mul(st,.62),c,'#ecd9a4'); c=b.mix(b.mul(sl,.55),c,'#6d5535')
    # rain and splash: attributes painted on the wall (foot, under spouts, under sill ends)
    dm=b.att('damp'); nz=b.noise(b.vec('MULTIPLY',co,(6.,6.,.5)),1.,5.,.6); d=b.ss(b.add(dm,b.mul(b.sub(b.add(b.mul(mid,.5),b.mul(nz,.5)),.5),.9)),.18,.95); c=b.mix(b.mul(d,.72),c,'#6b5337'); rn=b.att('run'); c=b.mix(b.mul(b.ss(b.add(rn,b.mul(b.sub(nz,.5),1.1)),.3,1.),.45),c,'#e3d5b8')
    st_=b.mul(b.ss(b.noise(b.vec('MULTIPLY',co,(4.5,4.5,.22)),1.,4.,.6),.54,.76),b.ss(b.noise(co,.45,2.),.45,.65)); c=b.mix(b.mul(st_,.3),c,'#80674a')
    ed=b.att('edge'); c=b.mix(b.mul(b.ss(ed,.3,.9),.3),c,'#e0cda4'); c=b.mix(b.mul(b.ss(ed,-.2,-.7),.4),c,'#574330')
    # lost plaster: small grey-brown rubble in mud shows, never red
    z=b.sep(b.n('TexCoord',out=3),2); lo=b.add(b.noise(b.vec('ADD',co,(3.1,7.7,1.3)),.6,7.,.6),b.add(b.mul(b.ss(z,1.0,0.),.05),b.mul(b.ss(ed,.2,1.),.05))); ls=b.ss(lo,.675-ruin,.687-ruin); lip=b.mul(b.ss(lo,.655-ruin,.677-ruin),b.sub(1.,ls))
    v3=b.t.nodes.new('ShaderNodeTexVoronoi'); b.set(v3.inputs['Vector'],b.vec('ADD',b.vec('MULTIPLY',co,(1.,1.,1.6)),b.vec('MULTIPLY',b.n('TexNoise',out=1,Vector=co,Scale=5.),(.12,.12,.12)))); v3.inputs['Scale'].default_value=7.5
    vd=v3.outputs['Distance']; rc=b.mix(b.sep(v3.outputs['Color'],0),'#5d5349','#94866f'); rc=b.mix(b.ss(vd,.40,.6),rc,'#8f7850'); rc=b.mix(.8,rc,grey(b,a2,.5,1.5),'MULTIPLY'); c=b.mix(b.mul(lip,.35),c,'#e2d2ac'); c=b.mix(ls,c,rc)
    h=b.add(b.add(b.mul(h1,.007),b.mul(h2,.0032)),b.add(b.mul(mid,.009),b.mul(lift,.03))); h=b.add(h,b.add(b.mul(rep,.004),b.mul(st,.0012))); h=b.sub(h,b.mul(sl,.0016)); h=b.sub(h,b.mul(ls,b.add(.014,b.mul(vd,.05))))
    if crack>0:
        k=b.tex('crack_tile',b.vec('ADD',co,(.4,1.7,.9)),1/4.); m=b.mul(b.ss(b.noise(co,.35,2.),.44,.56),crack); c,h=crackmix(b,c,h,b.mul(b.sep(k,0),m),b.mul(b.sep(k,1),m),b.add(b.mul(b.sub(b.sep(k,2),.5),m),.5),'#e6d6b2','#1d150d')
    c,h=ashmix(b,c,h,ash); return b.out(b.bsdf(c,.95,b.bump(h),.12),cheap or '#c0a981')
def clay3(ash=0.,crack=0.,name='clay3',ruin=0.,det=1.):
    """round 3 straw clay. Baked maps pl_* (plaster) and rb_* (rubble). Vertex attributes: edge, damp, run, loss (>0 = plaster gone, stone shows), inn (1 = whitish room inside), cap (1 = earth of the roof edge). object colour = the house's own clay"""
    b=NB(name); co=objco(b); oc=b.n('ObjectInfo',out=1); co2=b.vec('ADD',b.vec('MULTIPLY',co,(1.,1.,-1.)),(.37,.81,.23)); ed=b.att('edge'); ls0=b.att('loss')
    big=b.noise(co,.35,4.); mid=b.noise(co,2.1,6.,.6); fin=b.noise(co,9.,6.,.65); nz=b.noise(b.vec('MULTIPLY',co,(6.,6.,.5)),1.,5.,.6); wh=b.ss(b.noise(co,.8,3.),.45,.55)
    ha=b.tex('pl_h',co,1/2.4); hb=b.tex('pl_h',co2,1/3.5); A1=b.tex('pl_a',co,1/2.4); A2=b.tex('pl_a',co2,1/3.5); mxv=lambda i:b.add(b.mul(b.sep(A1,i),b.sub(1.,wh)),b.mul(b.sep(A2,i),wh)); al,st,cv=mxv(0),mxv(1),mxv(2); h=b.add(b.mul(b.mul(ha,.016*det),b.sub(1.,b.mul(wh,.75))),b.mul(b.mul(hb,.019*det),b.add(.25,b.mul(wh,.75))))
    # each lift and each repair is its own batch of mud
    vo=b.t.nodes.new('ShaderNodeTexVoronoi'); b.set(vo.inputs['Vector'],b.vec('ADD',b.vec('MULTIPLY',co,(.55,.55,.95)),b.vec('MULTIPLY',b.n('TexNoise',out=1,Vector=co,Scale=1.6,Detail=5.),(.5,.5,.5)))); vo.inputs['Scale'].default_value=1.; vr=b.sep(vo.outputs['Color'],0); vg=b.sep(vo.outputs['Color'],1); vast=b.noise(co,.13,3.)
    c=b.mix(b.ss(big,.3,.7),'#a98c63','#cdb58d'); c=b.mix(b.mul(b.ss(vast,.45,.66),.45),c,'#a99b80'); c=b.mix(b.mul(b.ss(vr,.62,.66),.45),c,'#c9b697'); c=b.mix(b.mul(b.ss(vg,.70,.73),.5),c,'#9b7c56'); c=b.mix(b.mul(b.ss(mid,.46,.72),.4),c,'#d8c6a3'); c=b.mix(b.mul(b.ss(fin,.5,.8),.35),c,'#927654'); c=b.mix(1.,c,oc,'MULTIPLY')
    # fresh repair: darker, straw-rich, crisp trowelled border
    rep=b.ss(b.add(b.noise(b.vec('ADD',co,(9.,4.,2.)),.62,3.,.5,.5),b.mul(b.sub(fin,.5),.05)),.622,.628); c=b.mix(b.mul(rep,.6),c,b.mix(vg,'#b99c70','#8a6b47')); h=b.add(h,b.mul(rep,.006))
    c=b.mix(1.,c,b.n('CombineColor',i0=b.ss(al,.30,.70,.55,1.45),i1=b.ss(al,.30,.70,.55,1.44),i2=b.ss(al,.30,.70,.56,1.42)),'MULTIPLY'); c=b.mix(b.mul(st,.75),c,'#e8d6a2'); c=b.mix(b.mul(cv,.78),c,'#4a3823')
    # rain, splash, runs
    dm=b.att('damp'); d=b.ss(b.add(dm,b.mul(b.sub(b.add(b.mul(mid,.5),b.mul(nz,.5)),.5),.9)),.18,.95); c=b.mix(b.mul(d,.62),c,'#66503a'); rn=b.att('run'); c=b.mix(b.mul(b.ss(b.add(rn,b.mul(b.sub(nz,.5),1.1)),.3,1.),.38),c,'#e0d3b8')
    st_=b.mul(b.ss(b.noise(b.vec('MULTIPLY',co,(4.5,4.5,.22)),1.,4.,.6),.54,.76),b.ss(b.noise(co,.45,2.),.45,.65)); c=b.mix(b.mul(st_,.52),c,'#6a5640'); c=tide(b,c,co,.55); c=b.mix(b.mul(b.ss(ed,.3,.9),.28),c,'#dccba7'); c=b.mix(b.mul(b.ss(ed,-.2,-.7),.45),c,'#4f3d2b')
    # lost plaster: thick broken rim, rubble in mud behind it
    l=b.add(ls0,b.add(b.mul(b.sub(mid,.5),.30),b.mul(b.sub(fin,.5),.42))); l=b.add(l,b.mul(b.sub(ha,.55),.30)); l=b.add(l,ruin); ls=b.ss(l,-.006,.010); lip=b.mul(b.ss(l,-.10,-.012),b.sub(1.,ls)); sh=b.mul(ls,b.ss(l,.13,.01)); lay=b.mul(b.ss(l,-.055,-.047),b.sub(1.,ls))
    rh=b.tex('rb_h',co,1/3.); ra=b.tex('rb_a',co,1/3.); rc=b.mix(.35,ra,b.mix(1.,ra,oc,'MULTIPLY')); rc=b.mix(b.mul(b.ss(b.noise(co,1.1,4.),.45,.7),.55),rc,'#a58c66'); rc=b.mix(b.mul(sh,.55),rc,'#2f2418'); c=b.mix(b.mul(lip,.30),c,'#dfcfac'); c=b.mix(b.mul(lay,.55),c,'#a68a62'); c=b.mix(ls,c,rc)
    h=b.sub(h,b.mul(lay,.006)); h=b.mix(ls,h,b.add(b.mul(rh,.060),-.050)); h=b.sep(h,0)
    # room side: worn whitish lime; roof edge: brown earth and grit
    inn=b.att('inn'); c=b.mix(b.mul(inn,.8),c,b.mix(big,'#cdbfa5','#e2d8c4')); cap=b.ss(b.add(b.att('cap'),b.mul(b.sub(fin,.5),.9)),.40,.62); c=b.mix(b.mul(cap,.75),c,b.mix(fin,'#6f5a40','#a58d68'))
    h=b.add(h,b.add(b.mul(mid,.008),b.mul(fin,b.add(.0035,b.mul(cap,.02)))))
    if crack>0:
        k=b.tex('crack_tile',b.vec('ADD',co,(.4,1.7,.9)),1/4.); m=b.mul(b.ss(b.noise(co,.35,2.),.54,.64),crack*.55); c,h=crackmix(b,c,h,b.mul(b.sep(k,0),m),b.mul(b.sep(k,1),m),b.add(b.mul(b.sub(b.sep(k,2),.5),m),.5),'#dccba6','#1d150d')
    c,h=grime(b,c,h,1.-min(ash,.6)); c,h=ashmix(b,c,h,ash); return b.out(b.bsdf(c,.95,b.bump(h),.12),'#b89f78')
def lime(ash=0.,crack=0.,name='lime',win=False,soot=None,tone=('#d9ccb2','#ece3d0')):
    """fine lime plaster smoothed by hand: long palm sweeps that show in side light"""
    b=NB(name); co=objco(b); h1=b.tex('lime_h',co,1/2.5); a1=b.tex('lime_a',co,1/2.5); h2=b.tex('lime_h',b.vec('ADD',co,(.31,.17,.63)),1/.71); big=b.noise(co,.7,5.); mid=b.noise(co,3.3,5.)
    pal=b.noise(b.vec('MULTIPLY',b.vec('ADD',co,b.vec('MULTIPLY',b.n('TexNoise',out=1,Vector=co,Scale=.9,Detail=2.),(1.5,1.5,1.5))),(1.,1.,2.0)),2.1,2.5,.45,.25); fin=b.math('SINE',b.add(b.mul(pal,64.),b.mul(mid,7.))); fm=b.ss(b.noise(co,1.2,2.),.5,.7)
    c=b.mix(b.ss(big,.3,.7),*tone); c=b.mix(b.mul(b.ss(mid,.5,.75),.35),c,'#cdbd9f'); c=b.mix(1.,c,b.n('CombineColor',i0=b.ss(a1,.1,.9,.80,1.10),i1=b.ss(a1,.1,.9,.79,1.10),i2=b.ss(a1,.1,.9,.77,1.10)),'MULTIPLY')
    st=b.mul(b.ss(b.noise(b.vec('MULTIPLY',co,(7.,7.,.35)),1.,4.,.6),.54,.76),b.ss(b.noise(co,.9,2.),.45,.62)); c=b.mix(b.mul(st,.2),c,'#a08c6c'); c=b.mix(b.mul(b.att('damp'),.5),c,'#8f7a5c')
    ed=b.att('edge'); fin_=b.noise(co,15.,7.,.68); lo=b.add(b.add(b.mul(ed,.55),b.mul(b.sub(mid,.5),.9)),b.mul(b.sub(fin_,.5),.75)); lo=b.math('MAXIMUM',lo,b.add(b.noise(b.vec('ADD',co,(3.,1.,6.)),1.55,7.,.64),b.sub(b.mul(b.sub(fin_,.5),.30),.165))); wear=b.ss(lo,.500,.512); lipw=b.mul(b.ss(lo,.462,.498),b.sub(1.,wear)); c=tide(b,c,co,.4); c=b.mix(b.mul(b.ss(b.noise(co,1.9,5.,.6),.52,.72),.28),c,'#a48c66'); c=b.mix(b.mul(lipw,.5),c,'#f4ecdb'); c=b.mix(b.mul(wear,.85),c,b.mix(fin_,'#8a6d45','#b3945f')); c=b.mix(b.mul(b.ss(ed,-.15,-.7),.35),c,'#7a6850')
    h=b.add(b.add(b.mul(h1,.0045),b.mul(h2,.0009)),b.add(b.mul(mid,.005),b.mul(pal,.014))); h=b.add(h,b.mul(b.mul(fin,fm),.00012)); h=b.add(b.sub(h,b.mul(wear,b.sub(.0036,b.mul(fin_,.0024)))),b.mul(fin_,.0010))
    if crack>0:
        if win: k=b.n('TexImage',props={'image':img('crack_win'),'extension':'EXTEND'},Vector=b.n('CombineXYZ',i0=b.mul(b.add(b.sep(b.n('TexCoord',out=3),0),1.95),1/3.9),i1=b.mul(b.sub(b.sep(b.n('TexCoord',out=3),2),2.7),1/3.1),i2=0.)); m=b.mul(crack,b.ss(b.math('ABSOLUTE',b.sep(b.n('NewGeometry',out=3),1)),.5,.8)); 
        else: k=b.tex('crack_tile',b.vec('ADD',co,(1.3,.2,2.9)),1/4.); m=b.mul(b.ss(b.noise(co,.5,2.),.46,.56),crack)
        c,h=crackmix(b,c,h,b.mul(b.sep(k,0),m),b.mul(b.sep(k,1),m),b.add(b.mul(b.sub(b.sep(k,2),.5),m),.5),'#f6f0e2','#241a11')
    c,h=grime(b,c,h,.9)
    if soot:                                  # years of lamp smoke: a plume that starts narrow and spreads under the lintel
        P=b.n('NewGeometry',out=0); u=b.sub(b.sep(P,2),soot[1]); w_=b.add(.07,b.mul(b.math('MAXIMUM',u,0.),.38)); x_=b.math('DIVIDE',b.add(b.sub(b.sep(P,0),soot[0]),b.mul(b.sub(b.noise(P,3.2,4.),.5),.22)),w_); s_=b.math('POWER',2.718,b.mul(b.mul(x_,x_),-1.)); s_=b.mul(b.mul(s_,b.ss(u,-.12,.04)),b.mul(b.ss(u,.62,.05),b.ss(b.noise(P,7.,5.,.65),.25,.6,.55,1.))); c=b.mix(b.mul(b.mul(s_,b.math('LESS_THAN',b.sep(P,1),.75)),.72),c,'#1c1611')
    c,h=ashmix(b,c,h,ash); return b.out(b.bsdf(c,.84,b.bump(h),.22),'#dccfb6')
def lime3(name='lime3',tone=('#c6b698','#dfd3bc'),wearamt=0.,floorz=0.,hands=(),ceil=2.9):
    """round 3 room plaster for close cameras: thin lime over clay, brushed, rubbed through at edges, scuffed and splashed low down, few hairline cracks"""
    b=NB(name); co=objco(b); P=b.n('NewGeometry',out=0); ha=b.tex('pl_h',co,1/2.4); A1=b.tex('pl_a',co,1/2.4); lh=b.tex('lime_a',co,1/1.7); big=b.noise(co,.8,5.); mid=b.noise(co,3.1,6.,.6); fin=b.noise(co,17.,6.,.65); ed=b.att('edge'); z=b.sub(b.sep(P,2),floorz)
    pal=b.noise(b.vec('MULTIPLY',b.vec('ADD',co,b.vec('MULTIPLY',b.n('TexNoise',out=1,Vector=co,Scale=1.1,Detail=2.),(1.2,1.2,1.2))),(1.,1.,2.6)),2.6,4.,.5,.3); br=b.noise(b.vec('MULTIPLY',b.vec('ADD',co,b.vec('MULTIPLY',b.n('TexNoise',out=1,Vector=co,Scale=1.4,Detail=1.),(.5,.5,.5))),(9.,9.,120.)),1.,4.,.6)
    c=b.mix(b.ss(big,.3,.7),*tone); c=b.mix(b.mul(b.ss(mid,.48,.72),.45),c,'#c3b18f'); c=b.mix(1.,c,b.n('CombineColor',i0=b.ss(lh,.1,.9,.82,1.12),i1=b.ss(lh,.1,.9,.81,1.12),i2=b.ss(lh,.1,.9,.79,1.12)),'MULTIPLY'); c=b.mix(b.mul(b.ss(b.sep(A1,0),.35,.68),.22),c,'#f0e8d8'); c=b.mix(b.mul(b.ss(b.sep(A1,2),.3,.9),.30),c,'#7c6748')
    # thin places where the clay shows through; old splashes and a grubby foot
    l=b.add(b.add(b.mul(b.noise(co,1.35,6.,.62),1.),b.mul(b.sub(fin,.5),.34)),b.add(b.mul(b.ss(ed,.25,1.),.22),b.mul(b.ss(z,.45,.0),.10))); l=b.add(l,wearamt); w=b.ss(l,.672,.680); lip=b.mul(b.ss(l,.645,.671),b.sub(1.,w)); c=b.mix(b.mul(lip,.5),c,'#f3ecdd'); c=b.mix(b.mul(w,.88),c,b.mix(fin,'#94774f','#b99b6c'))
    st=b.mul(b.ss(b.noise(b.vec('MULTIPLY',co,(8.,8.,.4)),1.,4.,.6),.52,.74),b.ss(b.noise(co,.9,2.),.42,.6)); c=b.mix(b.mul(st,.42),c,'#8a7350'); c=tide(b,c,co,.42,b.ss(b.add(z,b.mul(b.sub(big,.5),2.2)),ceil-1.1,ceil)); c=b.mix(b.mul(b.ss(b.add(b.mul(z,-1.),b.mul(b.sub(mid,.5),1.3)),-.75,.05),.5),c,'#83694a'); d=b.ss(b.add(b.att('damp'),b.mul(b.sub(mid,.5),.7)),.12,.75); c=b.mix(b.mul(d,.55),c,'#80694a'); c=b.mix(b.mul(b.ss(ed,-.1,-.6),.45),c,'#5f4e39')
    h=b.add(b.add(b.mul(ha,.0042),b.mul(pal,.0085)),b.add(b.mul(mid,.005),b.add(b.mul(br,.0008),b.mul(fin,.0009)))); h=b.sub(h,b.mul(w,b.sub(.0042,b.mul(fin,.0026)))); ro=.86; c,h=grime(b,c,h)
    for hx,hy,hz,sx,sy,sz in hands:            # hands and shoulders: greasy, darker, smoother
        q=b.vec('MULTIPLY',b.vec('SUBTRACT',P,(hx,hy,hz)),(1/sx,1/sy,1/sz)); e_=b.math('POWER',2.718,b.mul(b.dot(q,q),-1.)); e_=b.ss(b.add(e_,b.mul(b.sub(mid,.5),.7)),.25,.95); c=b.mix(b.mul(e_,.50),c,'#7a6040'); ro=b.sub(ro,b.mul(e_,.28))
    return b.out(b.bsdf(c,ro,b.bump(h),.2),'#c9bb9d')
def smear(b,c,h,col='#cbb489'):
    """plaster lapped over the edge of whatever is set in the wall: attribute pl = 1 at the wall face, 0 when it stands clear"""
    P=b.n('NewGeometry',out=0); k=b.ss(b.add(b.att('pl'),b.mul(b.sub(b.noise(P,7.,6.,.6),.5),1.5)),.82,.98); return b.mix(k,c,b.mix(b.tex('clay_a',P,1/1.3),b.mix(.5,col,'#80694a'),col)),b.add(b.mix(k,h,b.mul(b.tex('clay_h',P,1/1.3),.006)),b.mul(k,.004))
def stone(name,cols,ash=0.,attr=True,sc=1.,rough=.85,ring=None,emb=False,bk=1.,polish=0.):
    """per block colour from attribute rnd; tc = local coords"""
    b=NB(name); co=b.att('tc',True) if attr else b.n('NewGeometry',out=0); rn=b.att('rnd') if attr else b.att('rnd'); h1=b.tex('stone_h',co,1/1.5*sc); a1=b.tex('stone_a',co,1/1.5*sc); h2=b.tex('stone_h',b.vec('ADD',co,(.2,.5,.9)),1/.43*sc); mid=b.noise(co,4.*sc,5.)
    r=b.t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='LINEAR'; e=r.color_ramp.elements; e[0].color=lin(cols[0]);e[1].color=lin(cols[-1])
    for i,x in enumerate(cols[1:-1]): q=e.new((i+1)/(len(cols)-1)); q.color=lin(x)
    b.set(r.inputs[0],rn); c=r.outputs[0]; k=lambda x,l,u:b.n('CombineColor',i0=b.ss(x,.05,.95,l,u),i1=b.ss(x,.05,.95,l,u),i2=b.ss(x,.05,.95,l*.97,u*.98))
    c=b.mix(1.,c,k(a1,.38,1.65),'MULTIPLY'); c=b.mix(.6,c,k(mid,.5,1.5),'MULTIPLY'); c=b.mix(b.mul(b.ss(b.noise(co,1.7*sc,6.,.65),.55,.7),.4),c,'#8f8468'); ed=b.att('edge'); c=b.mix(b.mul(b.ss(ed,.35,1.),.28),c,'#a8997f')
    h=b.add(b.add(b.mul(h1,.012/sc),b.mul(h2,.004/sc)),b.mul(mid,.01/sc)); h=b.mul(h,bk); c,h=smear(b,c,h) if emb else (c,h); c,h=grime(b,c,h,.8*(1.-min(ash,.5)))
    if polish:                                # elbows, hands, jars: the front edge of the sill is darker, smoother, stained
        P=b.n('NewGeometry',out=0); e_=b.ss(b.add(b.sep(P,1),b.mul(b.sub(mid,.5),.22)),.36,.52); e_=b.mul(e_,b.ss(b.math('ABSOLUTE',b.sep(P,0)),1.05,.45)); c=b.mix(b.mul(e_,.45),c,'#6b543a'); h=b.mul(h,b.sub(1.,b.mul(e_,.65))); rough=b.sub(rough,b.mul(e_,polish)); t=b.noise(b.vec('MULTIPLY',P,(1.,1.,.3)),5.5,5.,.6); c=b.mix(b.mul(b.ss(t,.56,.60),.35),c,'#5d4a33'); c=b.mix(b.mul(b.ss(b.noise(P,23.,5.,.7),.62,.66),.4),c,'#d8cbb0')
    c,h=ashmix(b,c,h,ash,None,ring); return b.out(b.bsdf(c,rough,b.bump(h),.3),cols[len(cols)//2])
def paving(ash=0.,pale=0.,name='paving'):
    """trodden slabs: dust everywhere, stone colour only where feet have polished it"""
    b=NB(name); P=b.n('NewGeometry',out=0); st=b.att('stone'); rn=b.att('rnd'); co=b.vec('ADD',P,b.vec('MULTIPLY',b.n('CombineXYZ',i0=rn,i1=rn,i2=0.),(37.,53.,0.)))
    h1=b.tex('stone_h',co,1/1.3); a1=b.tex('stone_a',co,1/1.3); h2=b.tex('stone_h',co,1/.37); r=b.t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=lin('#5a544b'); e[1].color=lin('#82745f')
    for p,x in((.2,'#6f675a'),(.4,'#625b51'),(.6,'#857863'),(.78,'#70665a'),(.86,'#7c5c4b'),(.92,'#93866f')): q=e.new(p);q.color=lin(x)
    b.set(r.inputs[0],rn); c=b.mix(1.,r.outputs[0],grey(b,a1,.55,1.45),'MULTIPLY'); ed=b.att('edge'); du=b.noise(P,.55,7.,.62); fi=b.tex('clay_a',P,1/1.7)
    dust=b.ss(b.add(b.add(du,b.mul(b.sub(fi,.5),.35)),b.mul(ed,.16)),.40,.78,.26,.93); dc=b.mix(fi,'#8d7755','#c8b389'); c=b.mix(b.mul(dust,.85),c,dc); c=b.mix(pale,c,dc) if pale else c
    ea=b.mix(fi,'#7a6242','#bfa87e'); PA=b.tex('pl_a',P,1/2.4); PH=b.tex('pl_h',P,1/2.4); al=b.sep(PA,0); ea=b.mix(1.,ea,b.n('CombineColor',i0=b.ss(al,.3,.7,.55,1.45),i1=b.ss(al,.3,.7,.55,1.45),i2=b.ss(al,.3,.7,.56,1.42)),'MULTIPLY'); ea=b.mix(b.mul(b.sep(PA,2),.6),ea,'#4a3a26'); sr=b.sep(PA,1); wp=b.ss(b.noise(P,.4,3.),.5,.65); 
    c=b.mix(b.ss(st,.25,.8),ea,c); c=b.mix(b.mul(b.mul(sr,wp),.6),c,'#d9c58f'); c=b.mix(b.mul(b.att('damp'),.4),c,'#57462f'); big=b.noise(P,.23,4.); c=b.mix(b.mul(b.ss(big,.42,.66),.35),c,'#6d5a40'); c=tide(b,c,P,.7); c=b.mix(b.mul(b.ss(b.noise(P,26.,5.,.7),.60,.66),.35),c,'#d6c6a2')
    h=b.add(b.mul(st,b.add(b.mul(h1,.006),b.mul(h2,.0022))),b.mul(b.sub(1.,st),b.add(b.mul(b.tex('clay_h',P,1/1.7),.008),b.mul(PH,.020)))); h=b.mul(h,b.ss(dust,.2,.95,1.,.6)); c,h=grime(b,c,h,.75*(1.-min(ash,.6)),near=.22); c,h=ashmix(b,c,h,ash)
    ro=b.ss(b.mul(st,b.sub(1.,dust)),.3,.8,.96,.72); return b.out(b.bsdf(c,ro,b.bump(h),.25),'#857554')
def earth(name='earth',c0='#6d5638',c1='#a88f68',ash=0.):
    b=NB(name); P=b.n('NewGeometry',out=0); c=b.mix(b.ss(b.noise(P,.35,7.,.62),.35,.65),c0,c1); c=b.mix(1.,c,b.n('CombineColor',i0=b.ss(b.tex('clay_a',P,1/2.1),0.,1.,.45,1.6),i1=b.ss(b.tex('clay_a',P,1/2.1),0.,1.,.45,1.6),i2=b.ss(b.tex('clay_a',P,1/2.1),0.,1.,.45,1.6)),'MULTIPLY')
    h=b.add(b.mul(b.tex('clay_h',P,1/2.1),.02),b.mul(b.noise(P,3.,6.),.03)); c,h=ashmix(b,c,h,ash); return b.out(b.bsdf(c,.95,b.bump(h),.1),c1)
def wood(name='wood',c0='#4a3625',c1='#8c7050',ash=0.,emb=False,smcol='#cbb489',ring=None,dcol=('#8f8a82','#bdb7ac')):
    b=NB(name); co=b.att('tc',True); rn=b.att('rnd'); g=b.tex('wood_h',co,1/1.2,True); a=b.tex('wood_a',co,1/1.2,True); g2=b.tex('wood_h',b.vec('MULTIPLY',co,(1.,1.9,1.9)),1/.6,True); mid=b.noise(b.vec('MULTIPLY',co,(1.,6.,6.)),2.5,4.)
    c=b.mix(b.ss(b.add(a,b.mul(b.sub(rn,.5),.35)),.2,.85),c0,c1); c=b.mix(b.mul(b.ss(mid,.5,.75),.5),c,'#8f8473'); c=b.mix(b.ss(g,.34,.12),c,'#1f150c'); c=b.mix(b.mul(b.att('endg'),.5),c,'#9a7d58')
    h=b.add(b.add(b.mul(g,.004),b.mul(g2,.0014)),b.mul(mid,.004)); c,h=smear(b,c,h,smcol) if emb else (c,h); c,h=grime(b,c,h,.6,near=.10); c,h=ashmix(b,c,h,ash,None,ring,dcol); return b.out(b.bsdf(c,.72,b.bump(h),.3),'#5d4833')
def pot(name='pot',c0='#74462f',c1='#b08059',paint=False,ash=0.):
    b=NB(name); co=b.att('tc',True); rn=b.att('rnd'); v=b.att('v'); n1=b.noise(co,5.,6.); n2=b.noise(co,60.,4.); c=b.mix(b.ss(b.add(n1,b.mul(b.sub(rn,.5),.5)),.25,.75),c0,c1); c=b.mix(b.mul(b.ss(b.noise(co,1.3,4.),.50,.72),.35),c,'#5a4434'); c=b.mix(b.mul(b.ss(b.add(b.mul(n2,.5),b.mul(n1,.5)),.52,.60),.14),c,'#cdb594'); up_=b.sep(b.n('NewGeometry',out=1),2); c=b.mix(b.mul(b.ss(b.add(up_,b.mul(b.sub(n1,.5),.6)),.25,.85),.42),c,'#b3a084'); c=b.mix(b.mul(b.ss(b.add(v,b.mul(b.sub(n1,.5),.12)),.16,.03),.45),c,'#c4b492')
    h=b.add(b.mul(n1,.004),b.mul(n2,.0009))
    if paint:                                  # brushed by hand: see bake_tex2.py
        O=b.n('TexCoord',out=3); u=b.add(b.mul(b.math('ARCTAN2',b.sep(O,1),b.sep(O,0)),1/6.28319),.5); T=b.n('TexImage',props={'image':img('jug'),'extension':'REPEAT'},Vector=b.n('CombineXYZ',i0=u,i1=v,i2=0.)); k=b.mul(b.ss(T,.12,.8),b.ss(b.noise(co,45.,4.),.2,.42,.55,1.)); c=b.mix(b.mul(b.noise(co,1.6,3.),.35),c,'#c98f5c'); c=b.mix(b.mul(k,.9),c,b.mix(T,'#6a3a22','#2b1711')); h=b.add(h,b.mul(k,.00012)); h=b.add(h,b.mul(b.noise(co,14.,3.),.0022)); c=b.mix(b.mul(b.ss(b.noise(co,24.,5.,.65),.66,.70),.7),c,'#a9794f')
    else: h=b.add(h,b.mul(b.math('SINE',b.add(b.mul(v,150.),b.mul(n1,14.))),.00008))
    if not paint:                             # fired hard, turned, knocked: throwing lines, chips, runs of what was poured, soil on the foot
        P=b.n('NewGeometry',out=0); dr=b.mul(b.ss(b.noise(b.vec('MULTIPLY',co,(9.,9.,.7)),1.,4.,.6),.56,.66),b.ss(v,.25,.8)); c=b.mix(b.mul(dr,.38),c,'#4f3526'); ch=b.ss(b.noise(co,19.,5.,.7),.685,.695); c=b.mix(b.mul(ch,.75),c,'#c79f76'); h=b.sub(h,b.mul(ch,.0016)); h=b.add(h,b.mul(b.math('SINE',b.add(b.mul(v,420.),b.mul(n1,5.))),.00016)); h=b.add(h,b.mul(b.noise(co,210.,2.),.0005))
    c,h=grime(b,c,h,.75,near=.14); c,h=ashmix(b,c,h,ash); return b.out(b.bsdf(c,b.ss(n1,.3,.7,.6,.82),b.bump(h),.35),c0)
def straw(name='straw',c0='#7a5c32',c1='#c9a765',ash=0.):
    b=NB(name); co=b.att('tc',True); c=b.mix(b.ss(b.noise(co,40.,4.),.3,.7),c0,c1); c=b.mix(b.ss(b.att('edge'),.1,-.7),c,'#33230f'); c=b.mix(b.mul(b.ss(b.noise(co,6.,3.),.5,.7),.4),c,'#5b4527'); h=b.mul(b.noise(b.vec('MULTIPLY',co,(1.,1.,8.)),60.,3.),.003); c,h=ashmix(b,c,h,ash); return b.out(b.bsdf(c,.8,b.bump(h),.3),c0)
def pumice(name='pumice',p0='#b9af9f',p1='#e0d6c5',bk=.05):
    b=NB(name); co=b.n('TexCoord',out=3); P=b.n('NewGeometry',out=0); ri=b.n('ObjectInfo',out=5); c=b.mix(ri,p0,p1); c=b.mix(b.mul(b.ss(ri,.8,.95),.5),c,'#b89f8b'); n=b.noise(co,9.,4.); c=b.mix(b.ss(n,.42,.3),c,'#6e665a'); return b.out(b.bsdf(c,.95,b.bump(b.mul(n,bk)),.1),'#b5ab9b')
def pumice_bed():
    b=NB('pumbed'); P=b.n('NewGeometry',out=0); v=b.t.nodes.new('ShaderNodeTexVoronoi'); b.set(v.inputs['Vector'],P); v.inputs['Scale'].default_value=34.; v.inputs['Randomness'].default_value=1.
    v2=b.t.nodes.new('ShaderNodeTexVoronoi'); b.set(v2.inputs['Vector'],P); v2.inputs['Scale'].default_value=95.; c=b.mix(b.sep(v.outputs['Color'],0),'#b8ae9f','#e2d9c9'); c=b.mix(b.ss(v.outputs['Distance'],.35,.75),c,'#857c6f'); c=b.mix(b.mul(b.noise(P,.8,5.),.4),c,'#aba08f')
    h=b.add(b.mul(v.outputs['Distance'],-.022),b.mul(v2.outputs['Distance'],-.006)); return b.out(b.bsdf(c,.96,b.bump(h),.1),'#a89e8f')
def leaf(name='leaf',c0='#4c5736',c1='#8a9168'):
    b=NB(name); c=b.mix(b.n('ObjectInfo',out=5),c0,c1); c=b.mix(b.ss(b.n('NewGeometry',out=6),.4,.6),c,'#a3a78c'); d=b.bsdf(c,.6,None,.3); t=b.n('BsdfTranslucent',Color=b.mix(.5,c,'#8d9a40')); return b.out(b.n('MixShader',i0=.3,i1=d,i2=t))
def sea(deep='#123c5c'):
    b=NB('sea'); P=b.n('NewGeometry',out=0); d=b.n('CameraData',out=2); fade=b.ss(d,150.,4000.,1.,.12); big=b.noise(b.vec('MULTIPLY',P,(1.,1.6,1.)),.011,5.); w1=b.noise(b.vec('MULTIPLY',P,(1.,2.2,1.)),.14,6.,.62); w2=b.noise(P,1.1,5.,.6)
    c=b.mix(b.ss(big,.35,.65),deep,'#1f5f7b'); h=b.mul(b.add(b.mul(w1,1.6),b.mul(w2,.22)),fade); return b.out(b.bsdf(c,b.ss(d,150.,3000.,.16,.38),b.bump(h),.5))
def dark():
    b=NB('dark'); return b.out(b.bsdf('#0b0806',1.,None,0.))
def cloth(name='cloth',c0='#a8926c',c1='#cdbb97'):
    """hand-spun wool: uneven threads, woven bands of unequal width, faded folds, dirty hem"""
    b=NB(name); co=b.att('tc',True); x=b.sep(co,0); z=b.sep(co,2); wb=b.add(z,b.mul(b.sub(b.noise(b.vec('MULTIPLY',co,(5.,0.,2.)),1.,4.),.5),.016)); warp=b.math('SINE',b.add(b.mul(x,1500.),b.mul(b.noise(co,30.,2.),3.))); weft=b.math('SINE',b.add(b.mul(z,1250.),b.mul(b.noise(co,24.,2.),4.)))
    c=b.mix(b.ss(b.noise(co,2.6,6.,.6),.3,.7),c0,c1); th=b.noise(b.vec('MULTIPLY',co,(2.,2.,420.)),1.,3.,.7); tv=b.noise(b.vec('MULTIPLY',co,(420.,2.,2.)),1.,3.,.7)
    line=lambda n,lo,sc=1.:b.ss(b.noise(b.n('CombineXYZ',i0=n,i1=.3,i2=b.mul(wb,sc)),1.,2.,.4),lo,lo+.02)
    if name!='cloth': c=b.mix(b.mul(line(3.1,.56,9.),.85),c,'#c4b18c'); c=b.mix(b.mul(line(7.7,.60,26.),.8),c,'#3f2a22'); c=b.mix(b.mul(line(1.9,.63,34.),.7),c,'#a98a4e')
    else: c=b.mix(b.mul(line(5.3,.63,14.),.55),c,'#7a4a35')
    c=b.mix(1.,c,grey(b,b.add(b.mul(th,.6),b.mul(tv,.4)),.50,1.42),'MULTIPLY'); c=b.mix(b.mul(b.ss(b.noise(co,3.7,5.,.6),.5,.75),.35),c,'#c2ae8b'); c=b.mix(b.mul(b.ss(b.add(z,b.mul(b.sub(b.noise(co,6.,5.),.5),.6)),1.0,1.55),.6),c,'#6d5638'); c,h=grime(b,c,0.,.5,near=.08)
    d=b.bsdf(c,.95,b.bump(b.add(b.mul(b.mul(warp,weft),.0006),b.add(b.mul(b.noise(co,9.,5.),.006),b.mul(th,.0009)))),.08); return b.out(b.n('MixShader',i0=.18,i1=d,i2=b.n('BsdfTranslucent',Color=c)))

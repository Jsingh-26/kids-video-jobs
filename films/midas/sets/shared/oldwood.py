"""Old hewn timber for Cycles: solid wood, so rings on the long faces run round the edge into the end grain.
Shared shader. Mesh point attributes (all optional but wc): wc (vector, metres: x along the log, y,z measured from the pith),
rnd (0..1 per plank), edge (1 on arrises, 0 on faces), end (1 on end grain).
Without wc use coords='object' (long axis = local x, pith at `pith`), rnd then comes from the object.
    m=oldwood(name,(.36,.28,.20),(.17,.11,.07),grey=.5,dust=.4)        -> bpy material
"""
import bpy
class _N:
    """very small node writer"""
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,k,ins=None,out=0,**p):
        x=s.t.nodes.new('ShaderNode'+k)
        for a,b in p.items(): setattr(x,a,b)
        for a,b in (ins or {}).items(): s.set(x.inputs[a],b)
        return x.outputs[out] if out is not None else x
    def set(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        else:
            try: i.default_value=v
            except Exception: i.default_value=(*v,1)
    def m2(s,op,a,b=0,c=0): return s.n('Math',{0:a,1:b,2:c},operation=op)
    def add(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m2('ADD',r,b)
        return r
    def sub(s,a,b): return s.m2('SUBTRACT',a,b)
    def mul(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m2('MULTIPLY',r,b)
        return r
    def inv(s,a): return s.m2('SUBTRACT',1,a)
    def map(s,v,a,b,c=0,d=1): return s.n('MapRange',{'Value':v,'From Min':a,'From Max':b,'To Min':c,'To Max':d},interpolation_type='SMOOTHSTEP')
    def mix(s,f,a,b,blend='MIX'):
        x=s.t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=blend; s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def fmix(s,f,a,b): return s.n('Mix',{0:f,2:a,3:b})
    def attr(s,name,out='Fac'): x=s.t.nodes.new('ShaderNodeAttribute'); x.attribute_name=name; return x.outputs[out]
    def sep(s,v): x=s.t.nodes.new('ShaderNodeSeparateXYZ'); s.set(x.inputs[0],v); return x.outputs
    def xyz(s,a=0,b=0,c=0): return s.n('CombineXYZ',{0:a,1:b,2:c})
    def vm(s,op,a,b=(0,0,0),out=0,**k): return s.n('VectorMath',{0:a,1:b,**k},operation=op,out=out)
    def scl(s,v,x,y,z): return s.vm('MULTIPLY',v,(x,y,z))
    def noise(s,v,scale=1,detail=3,rough=.55,out=0): return s.n('TexNoise',{'Vector':v,'Scale':scale,'Detail':detail,'Roughness':rough},out=out)
def _cells(n,x,th,fx,ft,off):
    """2-d cells in (along the log, round the pith): returns metres-free offsets to the cell point and its random colour"""
    v=n.xyz(n.add(n.mul(x,fx),off),n.add(n.mul(th,ft),off*1.7),0.); c=n.n('TexVoronoi',{'Vector':v,'Scale':1.,'Randomness':.85},out=None,voronoi_dimensions='2D',feature='F1'); d=n.sep(n.vm('SUBTRACT',v,c.outputs['Position'])); r=n.t.nodes.new('ShaderNodeSeparateColor'); n.set(r.inputs[0],c.outputs['Color']); return n.m2('DIVIDE',d[0],fx),n.m2('DIVIDE',d[1],ft),r.outputs
def core(n,ring=.0036,knots=1.,checks=1.,warp=1.,coords='attr',pith=(.11,-.16)):
    if coords=='attr': wc=n.attr('wc','Vector'); r=n.attr('rnd'); edge=n.attr('edge'); end=n.attr('end')
    else: wc=n.vm('ADD',n.n('TexCoord',out='Object'),(0,*pith)); r=n.n('ObjectInfo',out='Random'); edge=0.; end=n.map(n.m2('ABSOLUTE',n.sep(n.n('TexCoord',out='Normal'))[0]),.6,.8)
    w0=n.vm('ADD',wc,n.xyz(n.mul(r,41.),0.,0.)); wn=n.vm('SUBTRACT',n.noise(n.scl(w0,.55,2.6,2.6),1,2,.5,out='Color'),(.5,.5,.5)); w1=n.vm('ADD',w0,n.scl(wn,0,.085*warp,.085*warp)); q=n.sep(w1); x=q[0]
    R=n.vm('LENGTH',n.xyz(0.,q[1],q[2]),out='Value'); th=n.m2('ARCTAN2',q[2],q[1]); wig=n.mul(n.sub(n.noise(n.scl(w0,2.2,3,3),1,2),.5),.05)
    # knots: branches, so they run out from the pith; the rings swell round them
    kc=0.; kh=0.
    if knots>0:
        dx,dt,c=_cells(n,x,th,1.05,.95,3.7); dm=n.mul(dt,R); jit=n.fmix(.35,1.,n.map(n.noise(n.scl(w1,24,24,24),1,2),.2,.8,.3,1.7)); d=n.mul(n.m2('SQRT',n.add(n.mul(dx,dx,.55),n.mul(dm,dm))),jit); on=n.m2('LESS_THAN',c[0],.34*knots); rad=n.map(c[1],0,1,.006,.019); kc=n.mul(on,n.map(n.m2('DIVIDE',d,rad),.80,1.10,1,0)); kh=n.mul(on,n.m2('EXPONENT',n.mul(n.m2('DIVIDE',d,rad),-.42))); kd=n.m2('DIVIDE',d,rad)
    R3=n.add(R,n.mul(kh,-.030) if knots>0 else 0.,n.mul(n.sub(n.noise(n.scl(w1,1.6,13,13),1,2),.5),.009*warp),n.mul(n.sub(n.noise(n.scl(w1,3.,75,75),1,2),.5),.0014))
    ph=n.add(n.m2('DIVIDE',R3,ring),n.mul(n.n('TexNoise',{'W':n.mul(R3,26.),'Scale':1.,'Detail':2.},noise_dimensions='1D'),6.)); fr=n.m2('FRACT',ph); late=n.mul(n.map(fr,.30,.90),n.map(fr,.94,1.,1,0)); yr=n.n('TexWhiteNoise',{'W':n.m2('FLOOR',ph)},noise_dimensions='1D'); band=n.n('TexNoise',{'W':n.mul(R3,85.),'Scale':1.,'Detail':3.},noise_dimensions='1D'); rg=n.add(n.mul(late,n.map(yr,0,1,.30,1.),.75),n.mul(n.map(band,.40,.68),.40))
    # checks: few, long, straight along the grain, tapering at both ends; on the end grain they are radial splits
    dx,dt,c=_cells(n,x,n.add(th,wig),.36,1.35,9.1); dm=n.m2('ABSOLUTE',n.add(n.mul(dt,R),n.mul(n.sub(n.noise(n.xyz(n.mul(x,9.),0,0),1,2),.5),.004))); tp=n.m2('SUBTRACT',1.,n.m2('POWER',n.m2('ABSOLUTE',n.mul(dx,n.map(c[2],0,1,.75,1.6))),2.)); wd=n.mul(n.m2('MAXIMUM',tp,0.),n.map(c[1],0,1,.0009,.0042),n.m2('LESS_THAN',c[0],.62)); ck=n.map(n.m2('DIVIDE',dm,n.m2('MAXIMUM',wd,1e-5)),.35,1.05,1,0)
    dx,dt,c=_cells(n,x,n.add(th,wig),1.05,6.5,21.3); dm=n.m2('ABSOLUTE',n.mul(dt,R)); tp=n.m2('SUBTRACT',1.,n.m2('POWER',n.m2('ABSOLUTE',n.mul(dx,2.2)),2.)); wd=n.mul(n.m2('MAXIMUM',tp,0.),.0011,n.m2('LESS_THAN',c[0],.40)); ck2=n.mul(n.map(n.m2('DIVIDE',dm,n.m2('MAXIMUM',wd,1e-5)),.3,1.05,1,0),.75)
    crack=n.mul(n.m2('MAXIMUM',ck,ck2),n.m2('MINIMUM',checks,1.)) if checks>0 else 0.
    pr=n.t.nodes.new('ShaderNodeSeparateColor'); n.set(pr.inputs[0],n.n('TexWhiteNoise',{'W':n.mul(r,977.)},out='Color',noise_dimensions='1D'))
    return dict(w0=w0,w=w1,R=R3,ring=rg,late=late,fib=n.noise(n.scl(w1,5,380,380),1,3,.6),fib2=n.noise(n.scl(w1,1.1,58,58),1,3,.6),core=kc,halo=kh,kd=kd if knots>0 else 0.,crack=crack,rnd=r,p=pr.outputs,edge=edge,end=end)
def oldwood(name,early,late,knot=None,ringw=.0036,grey=0.,dust=.3,grime=.6,knots=1.,checks=1.,rough=.68,tool=1.,vary=.28,hue=1.,bumpk=1.,inlay=None,gloss=0.,stain=.5,cap=1.,bark=0.,film=0.,lod=0,coords='attr',pith=(.11,-.16),dustcol=(.33,.275,.21)):
    n=_N(name); k=core(n,ringw,knots,checks,coords=coords,pith=pith); knot=knot or tuple(x*.5 for x in late); E=lambda f: tuple(x*f for x in early); L=lambda f: tuple(x*f for x in late)
    ct=n.map(k['p'][2],0,1,.62,1.05); c=n.mix(n.mul(n.map(k['ring'],.05,1.),ct),early,late); c=n.mix(n.map(k['fib2'],.35,.72,0,.34),c,E(.60)); c=n.mix(n.map(k['fib'],.42,.74,0,.38),c,L(.60))
    if knots>0: c=n.mix(n.mul(k['halo'],.55),c,L(.80)); kc=n.mix(n.map(n.m2('FRACT',n.mul(k['kd'],5.)),.2,.95),knot,tuple(x*1.7 for x in knot)); c=n.mix(n.mul(k['core'],.85),c,kc)
    # every plank its own age: value, warmth, greyness
    c=n.vm('SCALE',c,Scale=n.map(k['p'][0],0,1,1-vary*1.25,1+vary*.75)); c=n.mix(n.mul(n.map(k['p'][1],.25,1.),.55*hue),c,n.mix(1.,c,(.98,.80,.62),'MULTIPLY')); 
    st=n.noise(n.scl(k['w0'],.55,3.2,3.2),1,4,.62); c=n.mix(n.mul(n.map(st,.46,.72),stain),c,E(.40)); lt=n.noise(n.scl(n.vm('ADD',k['w0'],(7.,3.,1.)),.4,6,6),1,3,.6); c=n.mix(n.map(lt,.55,.75,0,.30),c,E(1.22))
    if grey>0: c=n.mix(n.mul(n.map(n.noise(n.scl(k['w0'],.9,8,8),1,4),.28,.68),grey,n.map(k['p'][1],0,1,1.15,.45)),c,(.185,.165,.142))
    jn=n.noise(n.scl(k['w0'],5,14,14),1,3); c=n.mix(n.mul(k['edge'],grime,n.map(jn,.22,.58,.25,1.)),c,E(.13)); c=n.mix(n.mul(k['end'],n.map(k['ring'],.1,1.),.60),c,L(.38)); c=n.mix(n.mul(k['end'],.34*cap),c,L(.62)); c=n.mix(n.mul(k['crack'],.93),c,(.012,.008,.006))
    # adze: rows of shallow scoops, each a cup meeting its neighbour in a soft ridge
    h=n.mul(k['fib2'],.0009)
    if tool>0:
        aw=n.vm('ADD',n.scl(k['w0'],6.2,9.5,9.5),n.scl(n.noise(n.scl(k['w0'],1.6,4,4),1,2,out='Color'),2.2,2.2,2.2)); av=n.n('TexVoronoi',{'Vector':aw,'Scale':1.,'Smoothness':.30,'Randomness':.9},out='Distance',feature='SMOOTH_F1'); am=n.map(n.noise(n.scl(k['w0'],.7,3,3),1,2),.34,.62,.25,1.); h=n.add(h,n.mul(av,av,am,.0088*tool)); fl=n.noise(n.scl(k['w0'],70,9,9),1,2,.5)
        if not lod: h=n.add(h,n.mul(fl,.00035*tool))
    h=n.add(h,n.mul(k['crack'],-.0075)); rg=n.add(rough,n.mul(k['ring'],-.08),n.mul(k['crack'],.25),n.mul(n.sub(k['fib2'],.5),.22))
    if not lod: h=n.add(h,n.mul(k['late'],n.inv(n.mul(k['end'],.4)),.00042),n.mul(k['fib'],.00050))
    if knots>0: h=n.add(h,n.mul(k['core'],.0011))
    if bark>0:
        b1=n.noise(n.scl(k['w0'],1.0,8,8),1,5,.6); bf=n.noise(n.scl(k['w0'],7,80,80),1,4,.65); bg=n.noise(n.scl(k['w0'],2.0,26,26),1,3,.6); bm=n.mul(n.map(b1,.60-bark*.07,.635-bark*.07),n.inv(k['end'])); c=n.mix(n.mul(n.inv(bm),n.inv(k['end']),.55),c,n.mix(n.map(k['fib2'],.3,.7),(.20,.180,.158),(.33,.305,.272))); bc=n.mix(n.map(n.add(n.mul(bf,.6),n.mul(bg,.4)),.36,.62),(.040,.031,.026),(.200,.165,.132)); c=n.mix(bm,c,bc); h=n.add(n.mul(h,n.inv(n.mul(bm,.6))),n.mul(bm,n.add(.007,n.mul(bf,.009),n.mul(bg,.010)))); rg=n.fmix(bm,rg,.93)
    if inlay: c,h2=inlay(n,c,k); h=n.add(h,h2)
    if film>0: ff=n.mul(n.map(n.noise(n.scl(k['w0'],1.1,5,5),1,6,.66),.36,.72),n.map(n.noise(n.scl(k['w0'],10,48,48),1,4,.7),.30,.62,.30,1.),film,n.inv(n.mul(k['crack'],.9))); c=n.mix(ff,c,dustcol); rg=n.fmix(ff,rg,.95)
    if dust>0:
        up=n.sep(n.n('NewGeometry',out='Normal'))[2]; p=n.n('NewGeometry',out='Position'); u=n.map(up,.35,.95); a=n.add(n.mul(n.noise(p,3.1,5,.62),.6),n.mul(n.noise(p,13.,4,.6),.4)); f=n.m2('MINIMUM',n.mul(u,n.map(a,.60-dust*.45,.78-dust*.36),min(1.,.6+dust*.6)),.97); d2=n.mix(n.noise(p,70,3),tuple(x*.82 for x in dustcol),tuple(x*1.2 for x in dustcol)); c=n.mix(f,c,d2); rg=n.fmix(f,rg,.96); h=n.add(h,n.mul(f,n.add(.0016,n.mul(n.noise(p,55,3),.0010))))
    b=n.n('Bump',{'Height':h,'Distance':1.,'Strength':.9*bumpk}); s=n.n('BsdfPrincipled',{'Base Color':c,'Roughness':rg,'Normal':b,'Specular IOR Level':.35 if film==0 else .2,'Coat Weight':gloss,'Coat Roughness':.25}); n.t.links.new(s,n.out.inputs[0]); return n.m

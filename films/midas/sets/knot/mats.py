"""Materials. Everything is computed; no image files."""
from util import *
def pbsdf(N,col,rough,nor=None,spec=.35,**k):
    d={'Base Color':col,'Roughness':rough,'Specular IOR Level':spec}
    if nor is not None: d['Normal']=nor
    d.update(k); return N.n('BsdfPrincipled',d)
def bark(name='bark',hair=False,dust=1.):
    N=mat(name)
    if hair:
        r=N.attr('rnd'); q=N.n('HairInfo',out=1) ; c=N.mix(N.white(r) if 0 else r,(.17,.07,.038),(.55,.36,.21)); 
        x=pbsdf(N,c,.62,None,.3); tr=N.n('BsdfTranslucent',{'Color':N.mix(.5,c,(.75,.42,.2))}); return N.endc(N.n('MixShader',{0:.35,1:x,2:tr}),(.33,.17,.085))
    uv=N.sep(N.uv()); L,A=uv[0],uv[1]; a=N.mul(N.add(A,N.mul(L,9.)),6.28318); ca,sa=N.m2('COSINE',a),N.m2('SINE',a); cid=N.attr('cid'); gr=N.attr('groove'); con=N.attr('contact'); geo=N.n('NewGeometry',out=None); P=geo.outputs['Position']
    def fib(l,r,det,rough=.6,off=0.): return N.noise(N.xyz(N.add(N.mul(L,l),off),N.mul(ca,r),N.add(N.mul(sa,r),N.mul(cid,37.))),1,det,rough,.35)
    f1=fib(46,2.6,4); f2=fib(95,7.5,4,.65,5); f3=fib(210,19,2,.6,9); big=N.noise(P,9,3); bl=N.noise(P,55,4,.6)
    c=N.mix(N.map(f1,.33,.68),(.085,.028,.015),(.300,.118,.058)); c=N.mix(N.map(f2,.46,.64,0,.8),c,(.47,.255,.145)); c=N.mix(N.map(f2,.34,.46,.85,0),c,(.030,.013,.007)); c=N.mix(N.map(f3,.50,.66,0,.7),c,(.60,.40,.25))
    c=N.mix(N.map(N.add(N.mul(cid,.7),N.mul(big,.6)),.35,.95,0,.55),c,(.24,.105,.052)); c=N.mix(N.map(big,.52,.72,0,.45),c,(.36,.235,.145))
    # worn paler and smoother on the high side of the lay, dark in the grooves
    c=N.mix(N.map(gr,.55,.12,0,.80),c,(.022,.0085,.005)); up=N.sep(geo.outputs['Normal'])[2]
    d=N.mul(N.map(up,-.1,.9),N.map(N.add(N.mul(bl,.75),N.mul(N.add(con,N.mul(N.m2('SUBTRACT',1,gr),.9)),.42)),.36,.78)); c=N.mix(N.mul(d,.85*dust),c,(.44,.355,.265)); 
    # some turns are dark with old grease, some have gone grey, dust lies on top
    hs=N.m2('FRACT',N.mul(cid,17.31)); c=N.mix(N.mul(N.map(hs,.72,.80),N.map(big,.30,.60,.25,.75)),c,(.030,.013,.0075)); c=N.mix(N.mul(N.map(hs,.24,.16),.50),c,N.mix(f2,(.12,.090,.066),(.36,.29,.22)))
    ec=N.attr('endc'); sp=N.noise(P,1500,3,.7); sq=N.noise(P,420,3,.6); ce=N.mix(N.map(sp,.36,.62),(.27,.145,.078),(.74,.54,.35)); ce=N.mix(N.map(sq,.50,.68,0,.45),ce,(.105,.048,.024)); c=N.mix(ec,c,ce)
    h=N.add(N.add(N.mul(f1,1.),N.mul(f2,.55)),N.mul(f3,.34)); h=N.add(N.mul(h,N.m2('SUBTRACT',1,ec)),N.mul(ec,N.mul(sp,.35))); nor=N.bump(h,.0021,1.); r=N.map(N.add(f2,N.mul(d,.5)),.35,.9,.52,.92); return N.endc(pbsdf(N,c,r,nor,.32),(.21,.095,.048))
def wood(name,tone=(.30,.17,.085),grey=.45,pol=1.,dust=.6,crack=1.,fresh=0.):
    """attributes: g = (along, across, through) in metres with a per-piece shift, pol 0..1 rubbed by hands, chk 0..1 deep crack, rnd"""
    N=mat(name); g=N.sep(N.attr('g','Vector')); x,y,z=g[0],g[1],g[2]; rnd=N.attr('rnd'); pl=N.mul(N.attr('pol'),pol); chk=N.attr('chk'); geo=N.n('NewGeometry',out=None); P=geo.outputs['Position']; sh=N.mul(rnd,91.)
    def gn(l,w,det=4,rough=.6,o=0.,dist=.0): return N.noise(N.xyz(N.add(N.add(N.mul(x,l),sh),o),N.mul(y,w),N.mul(z,w)),1,det,rough,dist)
    wob=gn(1.6,7,3); ry=N.add(y,N.mul(N.m2('SUBTRACT',wob,.5),.035)); rz=N.add(z,N.mul(N.m2('SUBTRACT',gn(1.3,5,3,.5,7),.5),.035)); rad=N.m2('SQRT',N.add(N.mul(ry,ry),N.mul(rz,rz))); ring=N.add(N.mul(N.m2('SINE',N.mul(rad,1150.)),.5),.5)
    f1=gn(5,85,5,.65); f2=gn(16,330,4,.65,3); f3=gn(26,820,3,.6,5); f4=gn(9,190,4,.65,8); big=N.noise(P,3.1,4,.55); mid=N.noise(P,17,4,.6)
    t=np.array(tone); c=N.mix(N.map(f1,.32,.70),tuple(t*.45),tuple(np.minimum(t*1.55,.8))); c=N.mix(N.mul(ring,.30),c,tuple(t*.42)); c=N.mix(N.map(f2,.50,.74,0,.55),c,tuple(np.minimum(t*2.1,.85))); c=N.mix(N.map(f2,.30,.45,.75,0),c,tuple(t*.18)); c=N.mix(N.map(f4,.36,.47,.7,0),c,tuple(t*.24)); c=N.mix(N.map(f3,.52,.66,0,.45),c,tuple(np.minimum(t*2.0,.8))); c=N.mix(N.map(f3,.36,.46,.55,0),c,tuple(t*.22))
    gy=N.map(N.add(N.mul(big,.6),N.mul(f1,.5)),.38,.75,grey*.35,min(1,grey*1.35)); c=N.mix(N.mul(gy,N.m2('SUBTRACT',1,N.mul(pl,.85))),c,N.mix(f2,(.17,.145,.12),(.40,.355,.30)))
    # every piece its own age: lighter, darker, greyer
    k_=N.m2('FRACT',N.mul(rnd,7.77)); c=N.n('VectorMath',{0:c,'Scale':N.map(k_,0,1,.68,1.22,False)},operation='SCALE'); c=N.mix(N.mul(N.map(N.m2('FRACT',N.mul(rnd,31.7)),.62,.95),.42*min(1,grey*1.6)),c,N.mix(f1,(.13,.112,.092),(.33,.295,.25)))
    # fine cracks along the grain, at two sizes, only in patches
    k1=N.m2('ABSOLUTE',N.m2('SUBTRACT',gn(1.0,62,3,.5,11,.12),.5)); w1=N.mul(N.map(k1,.006,.030,1,0),N.map(gn(1.1,9,2,.5,21),.42,.56)); k2=N.m2('ABSOLUTE',N.m2('SUBTRACT',gn(3.2,170,3,.5,31,.12),.5)); w2=N.mul(N.map(k2,.010,.045,1,0),N.map(gn(2.3,22,2,.5,41),.40,.58)); ck=N.m2('MAXIMUM',N.mul(N.m2('MAXIMUM',w1,N.mul(w2,.75)),crack),chk)
    c=N.mix(N.mul(pl,.62),c,N.mix(N.add(N.mul(f1,.5),N.mul(f3,.5)),tuple(t*.22),tuple(np.minimum(t*1.35,.6)))); c=N.mix(N.mul(ck,.93),c,(.012,.007,.004))
    up=N.sep(geo.outputs['Normal'])[2]; d=N.mul(N.mul(N.map(up,.2,.95),N.map(N.add(mid,N.mul(N.m2('SUBTRACT',.5,f2),.7)),.40,.68)),dust); d=N.mul(d,N.m2('SUBTRACT',1,N.mul(pl,.7))); c=N.mix(d,c,(.43,.35,.265)); wet=N.mul(N.attr('dirt'),N.map(N.add(N.sep(P)[2],N.mul(N.m2('SUBTRACT',N.add(N.mul(mid,.5),N.mul(big,.5)),.5),1.5)),.50,.16)); c=N.mix(N.mul(wet,.88),c,N.mix(mid,(.060,.039,.026),(.125,.083,.054))); dq=N.mul(N.attr('dirt'),N.map(N.add(N.add(N.mul(mid,.6),N.mul(big,.5)),N.mul(f1,.30)),.46,.70,.10,1.)); c=N.mix(N.mul(dq,.85),c,N.mix(N.noise(P,38,5,.65),(.085,.055,.036),(.235,.165,.110))); 
    if name in('wheel','old'):                                            # axle grease and road dirt round the hub
        q=N.sep(P); dz=N.m2('SUBTRACT',q[2],.5); ax=N.m2('SQRT',N.add(N.mul(q[0],q[0]),N.mul(dz,dz))); gs=N.mul(N.map(N.add(ax,N.mul(N.m2('SUBTRACT',mid,.5),.12)),.17,.075),N.map(N.m2('ABSOLUTE',q[1]),.60,.64)); c=N.mix(N.mul(gs,.80),c,(.022,.015,.011))
    st=N.map(N.noise(P,6.3,5,.65,1.),.60,.72,0,.45); c=N.mix(st,c,tuple(t*.30))
    h=N.add(N.add(N.mul(f1,.8),N.mul(f2,.6)),N.add(N.add(N.mul(f3,.30),N.mul(f4,.6)),N.mul(ck,-1.7))); nor=N.bump(h,.0024,N.m2('SUBTRACT',1,N.mul(pl,.62))); r=N.map(pl,0,1,.80,.36,False); r=N.add(r,N.mul(N.m2('SUBTRACT',f1,.5),.35)); return N.endc(pbsdf(N,c,N.m2('MINIMUM',r,1.),nor,.4),tuple(t*.8+np.array([.05,.045,.04])*2*grey))

def pegwood():
    """the peg: hard old wood, knife-cut, dark and shiny where hands have held it. pol = handled, chk = split, wc = position in the log"""
    import oldwood
    def hands(n,c,k):
        p=n.attr('pol'); q=n.attr('chk'); a=n.noise(n.scl(k['w0'],30,90,90),1,4,.6); f=n.mul(p,n.map(a,.25,.62,.55,1.)); c=n.mix(n.mul(f,.70),c,(.060,.027,.012)); e=n.attr('edge'); c=n.mix(n.mul(e,.50),c,(.30,.175,.090)); b=n.attr('bruise'); c=n.mix(n.mul(b,.75),c,n.mix(a,(.10,.065,.042),(.34,.235,.150))); return n.mix(n.mul(q,.95),c,(.008,.005,.004)),n.mul(n.noise(n.scl(k['w0'],14,260,260),1,3,.6),n.fmix(p,.0009,.00035))
    m=oldwood.oldwood('pegwood',(.250,.135,.066),(.085,.040,.020),ringw=.0022,grey=.05,dust=.0,grime=0.,knots=0,checks=0,rough=.50,tool=0,vary=0.,hue=0.,inlay=hands,gloss=.18,stain=.35,cap=.4); return m
def clay(name,a,b,soot=.4):
    N=mat(name); P=N.n('NewGeometry',out=0); n1=N.noise(P,3.1,5,.6); n2=N.noise(P,22,5,.65); n3=N.noise(P,160,3,.6); z=N.sep(P); st=N.noise(N.xyz(N.mul(z[0],9),N.mul(z[1],9),N.mul(z[2],1.1)),1,5,.65); c=N.mix(N.map(n1,.3,.7),a,b); c=N.mix(N.map(n2,.52,.74,0,.55),c,tuple(np.array(b)*1.45)); c=N.mix(N.map(st,.50,.72,0,soot),c,(.045,.030,.022)); up=N.sep(N.n('NewGeometry',out=1))[2]; c=N.mix(N.mul(N.map(up,.2,.8),N.map(n1,.35,.6,.3,.8)),c,(.40,.32,.235)); h=N.add(N.mul(n2,.8),N.mul(n3,.35)); return N.endc(pbsdf(N,c,.82,N.bump(h,.0045,.8),.3),a)

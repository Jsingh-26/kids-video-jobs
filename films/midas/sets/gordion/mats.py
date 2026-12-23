"""Materials: wood that is solid through and through, bronze from polished to green, iron, dust, stone, clay."""
from kit import *
LOD=0      # 1 = wide shots: leave out relief finer than a pixel, about a third quicker
def dusty(n,col,rough,amt,scale=9,tint=(.33,.27,.20)):
    """settled dust on upward faces"""
    p=pos(n); u=n.map(upness(n),.45,.98); a=n.noise(p,scale,5,.6); f=n.mul(u,n.map(a,.62-amt*.5,.86-amt*.45)); f=n.m2('MINIMUM',n.mul(f,min(1,.55+amt)),.96); c=n.mix(n.noise(p,60,3),tint,tuple(x*1.35 for x in tint)); return n.mix(f,col,c),n.fmix(f,rough,.95),f
import sys,os; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','shared')); import oldwood as _ow
def wood(name,early,late,knot,**k): return _ow.oldwood(name,early,late,knot,lod=LOD,**k)
def bronze(name,patina=.7,dust=.4,scale=1.,cav=None,gold=(.80,.50,.20),crust=1.,dcol=(.24,.185,.125)):
    """patina 0 polished gold-coloured bronze .. 1 green-brown"""
    n=mat(name); r=n.n('ObjectInfo',out='Random'); tc=n.n('TexCoord',out='Object'); p=n.vm('ADD',n.vm('SCALE',tc,Scale=scale),n.vm('SCALE',(13.1,7.7,3.3),Scale=n.mul(r,9.))); P=patina
    big=n.noise(p,9,6,.62); med=n.noise(p,34,6,.6,.6); fine=n.noise(p,170,4,.6); ham=n.vor(p,75); ao=n.n('AmbientOcclusion',{'Distance':.02},out='AO',samples=4); cv=n.map(ao,.35,.95,1,0)
    m=n.add(n.mul(big,.55),n.mul(med,.45),n.mul(cv,.22),n.mul(n.sub(r,.5),.12)); lo=.92-P*1.02; pat=n.map(m,lo,lo+.22)
    br=n.mix(n.map(n.noise(p,14,5),.3,.7),(.055,.030,.014),(.17,.095,.040)); gr=n.mix(n.map(fine,.3,.7),(.055,.096,.064),(.135,.200,.138)); gm=n.map(n.add(n.mul(med,.7),n.mul(big,.4),n.mul(cv,.18)),.74-P*.27,.88-P*.24); pc=n.mix(gm,br,gr); pc=n.mix(n.mul(n.map(n.noise(p,60,5,.7),.60,.74),gm),pc,(.27,.33,.25))
    metal=n.mix(n.map(big,.3,.7),gold,(gold[0]*.88,gold[1]*.76,gold[2]*.62)); metal=n.mix(n.mul(cv,.65),metal,(.20,.095,.030)); metal=n.mix(n.mul(n.map(med,.55,.75),.10+.5*P),metal,(.33,.17,.065))
    c=n.mix(pat,metal,pc); rg=n.add(n.fmix(pat,.17+.16*P,.62),n.mul(n.sub(med,.5),.22),n.mul(n.sub(fine,.5),.10)); mt=n.fmix(n.mul(pat,n.fmix(gm,.55,1.)),1.,0.)
    q=n.sep(tc); rr=n.vm('LENGTH',n.xyz(q[0],q[1],0),out='Value'); ag=n.m2('ARCTAN2',q[1],q[0]); cs=n.noise(n.xyz(n.mul(rr,1500.),n.mul(ag,1.6),n.mul(r,50.)),1,3,.7)          # polishing lines run round the bowl
    hv=n.n('TexVoronoi',{'Vector':n.vm('ADD',p,n.vm('SCALE',n.noise(p,40,2,out='Color'),Scale=.006)),'Scale':92.,'Smoothness':.45,'Randomness':.85},out='Distance',feature='SMOOTH_F1'); hk=n.map(n.noise(p,17,2),.30,.62,.35,1.)
    fp=n.map(n.noise(p,26,4,.6,.4),.44,.60); rg=n.add(rg,n.mul(n.inv(pat),n.add(n.mul(fp,.13),n.mul(n.map(cs,.35,.7),.12))))                                                  # handled, not mirror clean
    ck=n.mul(pat,gm,n.map(n.add(n.mul(n.noise(p,75,5,.72),.7),n.mul(n.vor(p,150),.3)),.42,.56)); ck2=n.mul(pat,n.map(n.noise(p,240,4,.7),.60,.70))
    if crust>0: c=n.mix(n.mul(ck,.75*crust),c,n.mix(n.map(fine,.35,.65),(.095,.130,.088),(.215,.235,.165))); c=n.mix(n.mul(ck2,.7*crust),c,(.030,.022,.014)); mt=n.mul(mt,n.inv(n.mul(ck,.9))); rg=n.fmix(ck,rg,.93)
    pit=n.mul(pat,n.map(n.vor(p,58),.035,.11,1,0),n.map(big,.50,.56)); c=n.mix(n.mul(pit,.9),c,(.02,.016,.010))
    scr=n.noise(n.scl(p,260,22,40),1,2,.5); h=n.add(n.mul(hv,hv,hk,.0011/scale),n.mul(cs,.000035),n.mul(ck,n.add(.0004,n.mul(fine,.0007)),crust/scale),n.mul(pit,-.0006),n.mul(ham,.0001/scale),n.mul(big,.0014/scale),n.mul(scr,.00004),n.mul(n.mul(pat,n.add(n.mul(med,.8),n.mul(fine,.5))),.0009/scale))
    if dust>0: c,rg,f=dusty(n,c,rg,dust,14,dcol); f=n.mul(f,.8); mt=n.mul(mt,n.inv(f))
    return n.end(n.pbr(c,rg,n.bump(h,1.,.8),mt))
def iron(name,dust=.3,rust=1.):
    n=mat(name); p=pos(n); a=n.noise(p,30,6,.65); b=n.noise(p,160,4,.6); c=n.mix(n.map(a,.35,.65),(.030,.022,.018),(.15,.062,.026) if rust>.5 else (.06,.045,.035)); c=n.mix(n.map(b,.55,.75),c,(.24,.105,.04) if rust>.5 else (.08,.06,.05)); rg=n.map(a,.3,.7,.55,.9)
    if dust>0: c,rg,_=dusty(n,c,rg,dust)
    return n.end(n.pbr(c,rg,n.bump(n.add(n.mul(a,.004),n.mul(b,.0012)),1.),.35))
def earth(name,a=(.17,.125,.085),b=(.30,.235,.165),sc=1.,far=False):
    n=mat(name); p=pos(n); x=n.noise(p,5*sc,7,.62); y=n.noise(p,45*sc,5,.65); z=n.noise(p,420*sc,3,.6); c=n.mix(n.map(x,.3,.7),a,b); c=n.mix(n.map(y,.5,.8,0,.6),c,tuple(t*.6 for t in a)); return n.end(n.pbr(c,.93,n.bump(n.add(n.mul(x,.03/sc),n.mul(y,.008/sc),n.mul(z,.0012/sc)),1.,.8),Specular_IOR_Level=.2))
def stone(name,dust=.4):
    n=mat(name); r=n.n('ObjectInfo',out='Random'); tc=n.vm('ADD',n.n('TexCoord',out='Object'),n.vm('SCALE',(31.,17.,5.),Scale=r)); a=n.noise(tc,14,6,.6); b=n.noise(tc,90,5,.65); base=n.n('ValToRGB',{0:r}); cr=base.node.color_ramp; cols=[(0,(.27,.23,.18)),(.2,(.38,.34,.28)),(.4,(.20,.175,.15)),(.55,(.33,.25,.18)),(.7,(.44,.41,.36)),(.85,(.22,.13,.09)),(1,(.30,.28,.25))]
    cr.interpolation='CONSTANT'
    for i,(t,c) in enumerate(cols):
        e=cr.elements[i] if i<2 else cr.elements.new(t); e.position=t; e.color=(*c,1)
    c=n.mix(n.map(a,.35,.7,0,.55),base,(.12,.10,.08)); c=n.mix(n.map(b,.5,.75,0,.45),c,(.48,.43,.36)); v=n.mul(n.map(n.m2('ABSOLUTE',n.sub(n.noise(tc,11,3,.5,1.),.5)),.0,.007,.6,0),n.map(r,.6,.7)); c=n.mix(v,c,(.55,.51,.44)); rg=n.map(b,.3,.7,.62,.9); c,rg,_=dusty(n,c,rg,dust,20,(.36,.29,.21))
    return n.end(n.pbr(c,rg,n.bump(n.add(n.mul(a,.006),n.mul(b,.0018),n.mul(n.noise(tc,420,3),.0004)),1.,.8)))
def simple(name,col,rough=.6,**k): n=mat(name); return n.end(n.pbr(col,rough,None,**k))
def glow(name,col,s): n=mat(name); return n.end(n.n('Emission',{'Color':(*col,1),'Strength':s}))

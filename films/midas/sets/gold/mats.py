"""Ordinary materials. Each returns a finished material with the gold front mixed in."""
from util import *; from gold import gild
def P(n): return n.t.nodes.new('ShaderNodeNewGeometry').outputs['Position']
def pbsdf(n,**k): return n.n('BsdfPrincipled',{a.replace('_',' '):b for a,b in k.items()})
def clay(G,o):
    """Phrygian brown-on-buff painted ware, burnished"""
    n=mat('clay'); p=n.n('VectorMath',{0:P(n),1:o},operation='SUBTRACT'); s=n.sep(p); x,y,z=s[0],s[1],s[2]; rad=n.m2('SQRT',n.add(n.mul(x,x),n.mul(y,y))); wob=n.add(n.mul(n.m2('SUBTRACT',n.noise(p,45,3),.5),.0017),n.mul(n.m2('SUBTRACT',n.noise(p,420,3,.6),.5),.00035)); zz=n.add(z,wob)
    ang=n.m2('DIVIDE',n.m2('ARCTAN2',y,x),2*math.pi); inside=n.attr('inside'); hand=n.attr('handle')
    def band(a,b,e=.00045): return n.mul(n.map(zz,a-e,a+e),n.map(zz,b-e,b+e,1,0))
    def tri(v): return n.mul(n.m2('ABSOLUTE',n.m2('SUBTRACT',n.m2('FRACT',v),.5)),2)
    lines=0
    for a,b in((.0855,.0905),(.0815,.0830),(.0575,.0590),(.0545,.0555),(.0345,.0360),(.0305,.0330),(.0085,.0140),(.0,.0035)): lines=n.m2('MAXIMUM',lines,band(a,b))
    # zigzag of nested triangles between the bands
    t=tri(n.add(n.mul(ang,22),n.mul(wob,14))); u=n.map(zz,.0605,.0800,0,1,False); k=n.m2('SUBTRACT',t,u); zig=n.mul(n.m2('MAXIMUM',n.map(n.m2('ABSOLUTE',k),.07,.10,1,0),n.mul(n.map(k,.26,.29),n.map(n.m2('ABSOLUTE',n.m2('SUBTRACT',n.m2('FRACT',n.mul(n.add(n.mul(ang,150),n.mul(z,900)),1)),.5)),.20,.28))),band(.0600,.0805))
    ck=n.m2('GREATER_THAN',n.mul(n.m2('SINE',n.mul(ang,2*math.pi*34)),n.m2('SINE',n.mul(n.add(zz,-.0373),math.pi/.0052))),0); chk=n.mul(ck,band(.0373,.0532))
    strp=n.map(n.add(n.m2('SINE',n.add(n.mul(n.add(z,n.mul(rad,1.0)),820),n.mul(n.noise(p,40,3),9.))),n.mul(n.m2('SUBTRACT',n.noise(p,150,4,.7),.5),1.6)),.0,.35)
    body=n.m2('MAXIMUM',lines,n.m2('MAXIMUM',zig,chk)); body=n.mul(body,n.m2('SUBTRACT',1,inside)); ins=n.mul(inside,n.map(zz,.0880,.0888)); pt=n.mix(hand,n.xyz(n.m2('MAXIMUM',body,ins)),n.xyz(n.mul(strp,.95))); pt=n.sep(pt)[0]
    rubz=n.add(n.map(zz,.0885,.0950),n.mul(hand,n.map(z,.088,.106))); wear=n.map(n.add(n.noise(p,120,6,.7),n.mul(rubz,.17)),.60,.70,1,.12); lap=n.noise(n.xyz(n.mul(ang,9.),n.mul(zz,260),3),1.,3,.55); brush=n.mul(n.map(lap,.30,.62,.62,1),n.map(n.noise(p,55,5,.65),.30,.55,.72,1)); paint=n.mul(n.mul(pt,wear),brush)
    base=n.mix(n.map(n.noise(p,28,5,.6),.3,.7),(.39,.205,.100,1),(.53,.31,.155,1)); base=n.mix(n.mul(n.map(n.noise(p,700,3,.6),.60,.72),.5),base,(.30,.14,.07,1)); fire=n.map(n.noise(n.vmap(p,(2,3,1)),16,3),.56,.72); base=n.mix(n.mul(fire,.5),base,(.20,.10,.06,1))
    c=n.mix(paint,base,(.060,.022,.012,1)); geo=n.t.nodes.new('ShaderNodeNewGeometry').outputs['Pointiness']; c=n.mix(n.mul(n.map(geo,.52,.57),.55),c,(.70,.45,.26,1))
    thr=n.mul(n.m2('SINE',n.mul(z,5200)),.000010); H=n.add(n.add(n.mul(paint,.00010),n.mul(n.noise(p,1400,4,.65),.00006)),n.add(thr,n.mul(n.noise(p,170,4,.6),.00035)))
    b=pbsdf(n,Base_Color=c,Roughness=n.add(n.mul(n.noise(p,60,5,.65),.30),.24),Normal=n.bump(H,1.),Specular_IOR_Level=.45,Coat_Weight=.12,Coat_Roughness=.28)
    Hg=n.add(n.mul(pt,-.00022),n.mul(n.noise(p,170,4,.6),.00010)); return gild(n,b,G,Hg,hammer=n.m2('SUBTRACT',.75,n.mul(inside,.3)),rough=.06,dirt=n.mul(pt,.42),flat=(.42,.21,.09))
def wine(G,o,r):
    n=mat('wine'); p=n.n('VectorMath',{0:P(n),1:o},operation='SUBTRACT'); s=n.sep(p); rad=n.m2('SQRT',n.add(n.mul(s[0],s[0]),n.mul(s[1],s[1]))); e=n.map(rad,r*.86,r*.99)
    c=n.mix(e,(.020,.0009,.0030,1),(.17,.010,.014,1)); H=n.mul(n.noise(p,38,2,.4),.00030); b=pbsdf(n,Base_Color=c,Roughness=.03,IOR=1.36,Normal=n.bump(H,1.),Subsurface_Weight=.14,Subsurface_Radius=(.006,.0006,.0006),Subsurface_Scale=1.)
    return gild(n,b,G,n.mul(n.noise(p,30,1,.35),.00055),hammer=.0,rough=.02,fine=.35)
def bread(G):
    n=mat('bread'); p=P(n); cut=n.attr('cut'); cr=n.attr('crumb'); h=n.attr('h'); up=n.attr('up'); hol=n.attr('hole')
    a=n.noise(p,30,6,.65); f=n.noise(p,210,6,.7); t=n.add(n.add(n.mul(a,.75),n.mul(f,.42)),n.mul(h,.55))
    c=n.mix(n.map(t,.40,.62),(.56,.275,.085,1),(.36,.135,.032,1)); c=n.mix(n.map(t,.64,.86),c,(.125,.040,.012,1)); c=n.mix(n.map(up,-.25,.25,.7,0),c,(.42,.23,.10,1))
    blist=n.map(n.vor(p,330,'F1'),.12,.30,1,0); c=n.mix(n.mul(blist,n.map(f,.5,.62,0,.5)),c,(.66,.36,.13,1))
    cc=n.mix(n.map(n.noise(n.vmap(p,scale=(1,1,1)),90,5,.65),.3,.7),(.74,.49,.235,1),(.50,.255,.09,1)); c=n.mix(cut,c,cc)
    flour=n.mul(n.map(n.add(n.noise(p,26,6,.72),n.mul(n.noise(p,480,4,.7),.45)),.70,.86),n.map(up,.1,.7)); flour=n.mul(flour,n.map(cut,.2,.8,1,.35)); c=n.mix(n.mul(flour,.80),c,(.80,.73,.62,1))
    k=n.mix(n.map(n.noise(p,60,4,.6),.3,.7),(.80,.62,.385,1),(.86,.70,.475,1)); k=n.mix(n.mul(hol,.38),k,(.66,.45,.24,1)); c=n.mix(cr,c,k)
    cell=n.vor(p,900,'F1'); cell2=n.vor(n.vmap(p,(1,2,3)),2100,'F1'); Hc=n.add(n.add(n.mul(cell,.00060),n.mul(cell2,.00030)),n.mul(n.noise(p,1300,4,.7),.00045)); crk=n.map(n.vor(n.n('VectorMath',{0:p,1:n.n('VectorMath',{0:n.noise(p,120,3,out=1),1:(.004,.004,.004)},operation='MULTIPLY')},operation='ADD'),120,'DISTANCE_TO_EDGE'),.0,.035)
    Hb=n.add(n.add(n.mul(n.noise(p,650,6,.68),.00052),n.mul(crk,.00016)),n.mul(blist,.00012)); H=n.m2('ADD',n.mul(Hb,n.m2('SUBTRACT',1,cr)),n.mul(Hc,cr))
    b=pbsdf(n,Base_Color=c,Roughness=n.mix(cr,n.xyz(n.map(f,.3,.7,.42,.72,False)),(.85,.85,.85,1)),Normal=n.bump(H,1.),Subsurface_Weight=n.add(n.mul(cr,.32),.06),Subsurface_Radius=(.0035,.0018,.0008),Subsurface_Scale=1.,Specular_IOR_Level=.4)
    return gild(n,b,G,n.add(n.mul(n.mul(Hb,n.m2('SUBTRACT',1,cr)),.10),n.mul(n.mul(Hc,cr),.35)),hammer=n.mul(n.m2('SUBTRACT',1,cr),.13),dirt=n.add(n.mul(hol,.55),n.mul(n.map(t,.66,.86),.30)),rough=n.mul(cr,.05),flat=(.45,.28,.13))
def grape(G):
    n=mat('grape'); p=P(n); r=n.attr('gid'); v=n.attr('pole'); w=n.white(n.xyz(r,r,3)); s=n.sep(w)
    c=n.mix(n.map(r,0,1,0,1,False),(.115,.010,.030,1),(.060,.012,.060,1)); c=n.mix(n.map(n.add(r,n.mul(n.noise(p,60,3),.5)),1.02,1.3),c,(.30,.055,.030,1)); c=n.mix(n.mul(n.map(n.noise(p,420,4,.6),.58,.72),.35),c,(.25,.04,.05,1))
    bl=n.noise(p,95,6,.68); rub=n.noise(n.vmap(p,(3,3,3)),42,4,.6); bloom=n.mul(n.map(bl,.34,.66,.20,1),n.map(rub,.38,.56)); bloom=n.mul(bloom,n.map(n.noise(p,1500,3,.6),.25,.6,.55,1)); scar=n.map(n.add(v,n.mul(n.m2('SUBTRACT',n.noise(p,900,3),.5),.0009)),.9984,.9991); stem=n.map(n.add(v,n.mul(n.m2('SUBTRACT',n.noise(p,900,3),.5),.0010)),.0012,.0021,1,0)
    c1=n.mix(n.mul(bloom,.42),c,(.30,.30,.44,1)); c1=n.mix(n.m2('MAXIMUM',scar,stem),c1,(.10,.055,.025,1)); H=n.add(n.mul(n.noise(p,300,4,.5),.00010),n.mul(scar,.0002))
    b=pbsdf(n,Base_Color=c1,Roughness=n.add(n.mul(bloom,.42),.16),Normal=n.bump(H,1.),Subsurface_Weight=n.m2('SUBTRACT',.92,n.mul(bloom,.35)),Subsurface_Radius=(.0075,.0016,.0020),Subsurface_Scale=1.,Specular_IOR_Level=.5)
    return gild(n,b,G,n.add(H,n.mul(n.noise(p,130,3,.5),.0007)),hammer=.50,rough=n.add(-.02,n.mul(bloom,.16)),flat=(.09,.02,.05))
def leaf(G,name,dark,light,vein,back,trans=.4,gloss=.42,edge=None,ham=.25):
    """leaf with 'vein' 0..1 and 'across' attributes"""
    n=mat(name); p=P(n); ve=n.attr('vein'); f2=n.noise(p,60,5,.65); c=n.mix(n.map(f2,.3,.7),(*dark,1),(*light,1)); c=n.mix(n.mul(n.map(n.noise(p,520,4,.65),.56,.70),.45),c,(light[0]*1.3,light[1]*1.15,light[2],1)); c=n.mix(n.mul(ve,.75),c,(*vein,1))
    if edge: c=n.mix(n.map(n.add(n.attr('rim'),n.mul(n.noise(p,130,4,.6),.35)),.98,1.18),c,(*edge,1))
    g=n.t.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing']; c=n.mix(n.mul(g,.7),c,(*back,1)); cell=n.vor(p,700,'DISTANCE_TO_EDGE'); H=n.add(n.add(n.mul(n.map(cell,0,.25),.00010),n.mul(ve,-.00022)),n.mul(n.noise(p,260,4,.6),.00020))
    b=pbsdf(n,Base_Color=c,Roughness=n.add(n.mul(f2,.25),gloss-.12),Normal=n.bump(H,1.),Specular_IOR_Level=.45); t=n.n('BsdfTranslucent',{'Color':n.mix(.5,c,(light[0]*2.2,light[1]*1.9,light[2]*.8,1)),'Normal':n.bump(H,1.)}); sh=n.n('MixShader',{0:trans,1:b,2:t})
    return gild(n,sh,G,H,hammer=ham,flat=light)
def woody(G,name,a,bb,rough=.7,ham=.3,sc=1.):
    n=mat(name); p=P(n); f=n.noise(p,160*sc,6,.7); c=n.mix(n.map(f,.35,.68),(*a,1),(*bb,1)); c=n.mix(n.map(n.noise(p,45*sc,3),.55,.7,0,.5),c,(a[0]*.5,a[1]*.5,a[2]*.5,1)); H=n.mul(n.noise(p,600*sc,5,.7),.0004/sc**.5)
    return gild(n,pbsdf(n,Base_Color=c,Roughness=rough,Normal=n.bump(H,1.),Subsurface_Weight=.1,Subsurface_Radius=(.002,.001,.0005),Subsurface_Scale=1.),G,n.mul(H,.7),hammer=ham,flat=tuple((x+y)/2 for x,y in zip(a,bb)))
def petal(G):
    n=mat('petal'); p=P(n); u,v,t=n.attr('across'),n.attr('along'),n.attr('ring'); s=n.attr('pid')
    veins=n.noise(n.xyz(n.mul(n.add(u,n.mul(s,9)),n.add(16,n.mul(v,6))),n.mul(v,1.3),n.mul(s,50)),1.6,4,.6); vv=n.map(veins,.42,.62)
    c=n.mix(n.map(t,.05,.85),(.78,.085,.135,1),(.90,.33,.35,1)); c=n.mix(n.mul(n.map(v,.45,1.),.55),c,(.95,.62,.58,1)); c=n.mix(n.mul(n.map(v,.35,.0),.85),c,(.86,.66,.36,1)); c=n.mix(n.mul(vv,.15),c,(.60,.05,.12,1)); c=n.mix(n.mul(n.map(n.noise(p,90,5,.65),.60,.74),.35),c,(.93,.66,.62,1))
    ed=n.map(n.add(v,n.mul(n.noise(p,260,4,.65),.06)),1.0,1.045); c=n.mix(n.mul(ed,n.map(n.noise(p,70,3),.5,.62,0,.8)),c,(.50,.22,.13,1))
    H=n.add(n.add(n.mul(vv,.000035),n.mul(n.noise(p,180,4,.6),.00045)),n.mul(n.noise(p,3200,2,.5),.00002)); N=n.bump(H,1.)
    b=pbsdf(n,Base_Color=c,Roughness=.52,Normal=N,Sheen_Weight=.25,Sheen_Roughness=.4,Specular_IOR_Level=.3); tr=n.n('BsdfTranslucent',{'Color':n.mix(.35,c,(1.,.27,.22,1)),'Normal':N}); return gild(n,n.n('MixShader',{0:.42,1:b,2:tr}),G,H,hammer=.22,flat=(.78,.24,.28))
def plume(G):
    n=mat('plume'); p=P(n); r=n.attr('pid'); h=n.attr('hair'); c=n.mix(n.map(n.add(r,n.mul(n.noise(p,30,3),.4)),.25,1.05),(.30,.115,.080,1),(.55,.32,.19,1)); c=n.mix(n.mul(h,.85),c,(.95,.80,.62,1)); b=pbsdf(n,Base_Color=c,Roughness=.5,Specular_IOR_Level=.4); t=n.n('BsdfTranslucent',{'Color':n.mix(.4,c,(.95,.70,.42,1))}); return gild(n,n.n('MixShader',{0:n.add(.35,n.mul(h,.25)),1:b,2:t}),G,0,hammer=0,fine=0,flat=(.45,.30,.20))
def stone(G):
    n=mat('stone'); p=P(n); a=n.noise(p,60,7,.65); c=n.mix(n.map(a,.3,.7),(.15,.135,.12,1),(.34,.31,.27,1)); c=n.mix(n.map(n.noise(p,420,4,.6),.6,.68),c,(.55,.52,.46,1)); vn=n.map(n.m2('ABSOLUTE',n.m2('SUBTRACT',n.noise(n.vmap(p,(4,4,4)),38,4,.6),.5)),.0,.018,.8,0); c=n.mix(vn,c,(.62,.58,.50,1)); H=n.add(n.mul(n.noise(p,500,6,.7),.0005),n.mul(a,.0012)); return gild(n,pbsdf(n,Base_Color=c,Roughness=n.map(a,.3,.7,.5,.8),Normal=n.bump(H,1.)),G,n.mul(H,.5),hammer=.8,flat=(.25,.23,.20))
def bronze(G):
    n=mat('bronze'); p=P(n); a=n.noise(p,130,7,.7); g=n.map(n.noise(n.vmap(p,(2,7,1)),75,6,.7),.44,.58); pt=n.t.nodes.new('ShaderNodeNewGeometry').outputs['Pointiness']; c=n.mix(n.map(a,.3,.7),(.080,.048,.028,1),(.20,.120,.062,1)); c=n.mix(n.mul(g,.8),c,(.085,.150,.110,1)); e=n.map(pt,.51,.56); c=n.mix(n.mul(e,.5),c,(.45,.29,.15,1)); d=n.vor(p,190)
    H=n.add(n.mul(n.mul(d,d),.0004),n.add(n.mul(n.noise(p,900,6,.7),.00022),n.mul(g,.0001))); return gild(n,pbsdf(n,Base_Color=c,Metallic=n.m2('SUBTRACT',.8,n.mul(g,.75)),Roughness=n.add(n.mul(g,.35),n.map(a,.3,.7,.34,.58,False)),Normal=n.bump(H,1.)),G,n.mul(H,.6),hammer=1.5,dirt=n.mul(g,.13),flat=(.25,.13,.06))
def linen(G):
    n=mat('linen'); p=P(n); uv=n.uv(); q=n.n('VectorMath',{0:uv,1:n.n('VectorMath',{0:n.noise(uv,14,3,out=1),1:(.004,.004,0)},operation='MULTIPLY')},operation='ADD'); s=n.sep(q); f=1/.00115; x,y=n.mul(s[0],f),n.mul(s[1],f)
    # plain weave: warp and weft threads of uneven thickness, passing over and under
    thx=n.noise(n.xyz(n.m2('FLOOR',x),n.mul(y,.035),1),1.7,2); thy=n.noise(n.xyz(n.mul(x,.035),n.m2('FLOOR',y),5),1.7,2)
    cx=n.m2('ABSOLUTE',n.m2('SINE',n.mul(x,math.pi))); cy=n.m2('ABSOLUTE',n.m2('SINE',n.mul(y,math.pi))); cx=n.m2('POWER',cx,n.map(thx,.3,.7,1.3,.4,False)); cy=n.m2('POWER',cy,n.map(thy,.3,.7,1.3,.4,False)); par=n.m2('SINE',n.mul(n.add(n.m2('FLOOR',x),n.m2('FLOOR',y)),math.pi)); ov=n.m2('SUBTRACT',n.m2('PINGPONG',n.add(n.m2('FLOOR',x),n.m2('FLOOR',y)),1),.5)
    H=n.m2('MAXIMUM',n.mul(cx,n.add(1,n.mul(ov,.6))),n.mul(cy,n.add(1,n.mul(ov,-.6)))); slub=n.add(n.mul(n.map(thx,.55,.8),.5),n.mul(n.map(thy,.55,.8),.5)); H=n.add(H,n.mul(slub,.5))
    c=n.mix(n.map(n.noise(p,9,5,.6),.3,.7),(.47,.385,.275,1),(.57,.485,.365,1)); c=n.mix(n.mul(slub,.5),c,(.50,.40,.27,1)); c=n.mix(n.map(H,.25,.75,.65,0),c,(.26,.195,.125,1)); st=n.attr('stripe'); c=n.mix(n.mul(st,.88),c,n.mix(n.noise(p,300,3),(.23,.030,.022,1),(.36,.065,.040,1)))
    stain=n.map(n.noise(n.vmap(p,(1,5,0)),7,5,.65),.60,.72); c=n.mix(n.mul(stain,.20),c,(.40,.27,.15,1)); HH=n.add(n.mul(H,.00030),n.mul(n.noise(p,2500,3,.7),.00012)); N=n.bump(HH,1.)
    b=pbsdf(n,Base_Color=c,Roughness=.85,Normal=N,Sheen_Weight=.35,Sheen_Roughness=.45,Specular_IOR_Level=.2); t=n.n('BsdfTranslucent',{'Color':c}); return gild(n,n.n('MixShader',{0:.12,1:b,2:t}),G,n.mul(HH,.9),hammer=0,rough=.10,fine=.25,dirt=n.map(H,.15,.7,.5,0),flat=(.50,.42,.31))
def wood(G):
    n=mat('wood'); p=P(n); r=n.attr('gid'); q=n.vmap(n.n('VectorMath',{0:p,1:n.xyz(n.mul(r,31),n.mul(r,17),n.mul(r,5))},operation='ADD'),scale=(1,1,1)); s=n.sep(q); wv=n.noise(n.vmap(q,scale=(1.3,7,7)),1.6,3,.5); ring=n.add(n.mul(s[1],62),n.mul(wv,16)); g=n.m2('PINGPONG',ring,1); fib=n.noise(n.vmap(q,scale=(14,520,520)),1,5,.65); fib2=n.noise(n.vmap(q,scale=(5,120,120)),1,4,.6)
    t=n.add(n.add(n.mul(g,.35),n.mul(fib,.40)),n.mul(fib2,.45)); c=n.mix(n.map(t,.35,.60),(.050,.022,.010,1),(.165,.080,.036,1)); c=n.mix(n.map(t,.60,.86),c,(.30,.165,.080,1)); c=n.mix(n.mul(n.map(n.noise(p,6,5,.65),.45,.68),.45),c,(.24,.165,.105,1)); c=n.mix(n.mul(n.map(n.noise(n.vmap(p,(4,1,0)),11,6,.7),.58,.66),.55),c,(.030,.014,.008,1))
    sc=n.map(n.m2('ABSOLUTE',n.m2('SUBTRACT',n.noise(n.n('Mapping',{'Vector':p,'Location':(1,2,3),'Rotation':(0,0,.9),'Scale':(1/9,1/300,1.)},vector_type='TEXTURE'),1,1),.5)),0,.010,1,0); sc=n.mul(sc,n.map(n.noise(p,14,2),.5,.58)); c=n.mix(n.mul(sc,.5),c,(.34,.21,.12,1)); H=n.add(n.add(n.mul(fib,.00055),n.mul(fib2,.0010)),n.add(n.mul(sc,-.00035),n.mul(n.noise(p,30,4),.0012)))
    return gild(n,pbsdf(n,Base_Color=c,Roughness=n.map(n.add(n.noise(p,18,5,.65),n.mul(fib,.2)),.40,.80,.30,.66),Normal=n.bump(H,1.),Specular_IOR_Level=.45),G,n.mul(H,.6),hammer=.5,dirt=n.map(t,.5,.35,0,.4),flat=(.17,.085,.040))

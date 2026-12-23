"""The gold itself, and the travelling front that turns any ordinary material into it."""
import bpy, numpy as np
from util import *
W_EDGE=.02; A_NOISE=.13
class Gild:
    """one per object: touch point, reach and the amount 0..1"""
    def __init__(s,key,touch,reach,amount): s.key,s.touch,s.reach,s.g=key,touch,reach,amount
GOLDTREE=None
def gold_group():
    """node group: inputs Vector, Height (the object's own small relief, metres), Hammer 0..1, Dirt 0..1 -> BSDF"""
    global GOLDTREE
    if GOLDTREE and GOLDTREE.name in bpy.data.node_groups: return GOLDTREE
    g=bpy.data.node_groups.new('gold22','ShaderNodeTree'); I=g.interface
    for n,t,d in(('Vector','NodeSocketVector',None),('Height','NodeSocketFloat',0),('Hammer','NodeSocketFloat',1),('Dirt','NodeSocketFloat',0),('Rough','NodeSocketFloat',0),('Fine','NodeSocketFloat',1)):
        x=I.new_socket(n,in_out='INPUT',socket_type=t)
        if d is not None: x.default_value=d
    I.new_socket('BSDF',in_out='OUTPUT',socket_type='NodeSocketShader')
    class G(NT):
        def __init__(s): s.t=g; s.out=g.nodes.new('NodeGroupOutput')
    n=G(); gi=g.nodes.new('NodeGroupInput').outputs; v=gi['Vector']; fine=gi['Fine']
    # hand hammering: shallow dishes that overlap, two sizes
    hv=n.n('VectorMath',{0:v,1:n.n('VectorMath',{0:n.noise(v,60,2,out=1),1:(.006,.006,.006)},operation='MULTIPLY')},operation='ADD'); d1=n.vor(hv,78,'SMOOTH_F1',Smoothness=.55); d2=n.vor(n.vmap(hv,(3,1,2)),150,'SMOOTH_F1',Smoothness=.5); h1=n.mul(n.mul(d1,d1),n.mul(n.map(n.noise(v,35,2),.3,.7,.35,1),.00095)); h2=n.mul(n.mul(d2,d2),.00022)
    ham=n.mul(n.add(h1,h2),gi['Hammer'])
    sag=n.mul(n.noise(v,55,3,.5),.0006); grain=n.mul(n.noise(v,2600,3,.6),n.mul(.000010,fine)); pit=n.mul(n.map(n.noise(v,900,2,.5),.66,.74),-.00003)
    # fine scratches: thin contour lines of stretched noise, four directions, broken up by a patch mask
    sc=0
    for k,(r,sx,sy) in enumerate((((.3,.2,.5),420,9),((1.2,.7,-.9),560,14),((-.6,1.4,2.0),380,7),((.9,-1.1,1.1),700,20))):
        q=n.n('Mapping',{'Vector':v,'Location':(k*2.1,k*1.3,k),'Rotation':r,'Scale':(1/sx,1/sy,1/11.)},vector_type='TEXTURE'); l=n.m2('ABSOLUTE',n.m2('SUBTRACT',n.noise(q,1,1,.4),.5)); line=n.map(l,.0,.012+.004*k,1,0); msk=n.map(n.noise(v,70+25*k,2,.5),.56,.66); sc=n.m2('MAXIMUM',sc,n.mul(line,msk))
    H=n.add(n.add(n.add(ham,n.mul(sag,.35)),n.add(grain,pit)),n.add(gi['Height'],n.mul(sc,-.000014))); N=n.bump(H,1.0)
    geo=g.nodes.new('ShaderNodeNewGeometry'); pt=geo.outputs['Pointiness']; edge=n.map(pt,.515,.56); crev=n.map(pt,.488,.45)
    big=n.noise(v,22,4,.6); med=n.noise(n.vmap(v,(5,5,5)),110,5,.65); smudge=n.map(n.noise(n.vmap(v,(9,2,4)),75,3,.6),.50,.60)
    r=n.add(.17,n.mul(n.map(med,.3,.75,0,1,False),.17)); r=n.add(r,n.mul(smudge,n.mul(.10,fine))); r=n.add(r,n.mul(sc,.12)); r=n.add(r,n.mul(crev,.18)); r=n.m2('SUBTRACT',r,n.mul(edge,.05)); r=n.m2('MAXIMUM',n.add(n.add(r,gi['Rough']),n.mul(gi['Dirt'],.25)),.09)
    c=n.mix(n.map(big,.35,.68),(1.0,.63,.205,1),(1.0,.72,.31,1)); c=n.mix(n.mul(n.map(med,.55,.75),n.mul(.30,fine)),c,(.93,.46,.12,1)); c=n.mix(n.mul(edge,.45),c,(1.0,.75,.37,1)); c=n.mix(n.m2('MINIMUM',n.add(n.mul(crev,.55),n.mul(gi['Dirt'],.7)),.85),c,(.38,.145,.035,1))
    b=n.n('BsdfPrincipled',{'Base Color':c,'Metallic':1.,'Roughness':r,'Normal':N,'Specular Tint':(1.,.88,.62,1)}); g.links.new(b,n.out.inputs[0]); GOLDTREE=g; return g
def gild(n,ordinary,G,height=0,hammer=1.,dirt=0,rough=0,fine=1.,vec=None,flat=None):
    """mix ordinary shader and gold by the front. flat: plain colour used for light that has already bounced (much faster, looks the same)"""
    geo=n.t.nodes.new('ShaderNodeNewGeometry'); P=geo.outputs['Position']
    x=n.t.nodes.new('ShaderNodeGroup'); x.node_tree=gold_group()
    for k,v in(('Vector',vec or P),('Height',height),('Hammer',hammer),('Dirt',dirt),('Rough',rough),('Fine',fine)): n.set(x.inputs[k],v)
    d=n.m2('DIVIDE',n.n('VectorMath',{0:P,1:G.touch},out=1,operation='DISTANCE'),G.reach); d=n.m2('MINIMUM',d,n.m2('SUBTRACT',1.,n.mul(.25,n.m2('EXPONENT',n.m2('DIVIDE',n.m2('SUBTRACT',.75,d),.6)))))       # far ends are squeezed in under 1
    s=1/G.reach; a=n.noise(P,3.2*s,2,.5); b=n.noise(P,14*s,5,.62); c=n.vor(P,70*s); f=n.add(n.add(n.mul(n.m2('SUBTRACT',a,.5),1.5),n.mul(n.m2('SUBTRACT',b,.5),1.35)),n.mul(n.m2('SUBTRACT',c,.45),.28)); f=n.m2('MINIMUM',n.m2('MAXIMUM',f,-1),1)
    front=n.m2('DIVIDE',n.add(n.add(d,n.mul(f,A_NOISE)),A_NOISE),1+2*A_NOISE)          # 0..1 over the object; also saved as an AOV so the film can wipe at any speed
    g=n.n('Value'); g.node.name='GILD_'+G.key; g.default_value=G.g; thr=n.add(n.mul(g,1+2*W_EDGE),-W_EDGE); m=n.map(front,n.add(thr,-W_EDGE*.5),n.add(thr,W_EDGE*.5),1,0)
    aov=n.t.nodes.new('ShaderNodeOutputAOV'); aov.aov_name='front'; n.set(aov.inputs['Color'],n.xyz(n.m2('MAXIMUM',front,.001),m,1))
    sh=n.n('MixShader',{0:m,1:ordinary,2:x.outputs[0]})
    if flat:
        g2=n.m2('GREATER_THAN',g,.5); q=n.n('MixShader',{0:g2,1:n.n('BsdfDiffuse',{'Color':(*flat,1)}),2:n.n('BsdfPrincipled',{'Base Color':(1.,.73,.33,1),'Metallic':1.,'Roughness':.35})}); lp=n.t.nodes.new('ShaderNodeLightPath'); sh=n.n('MixShader',{0:n.m2('MAXIMUM',lp.outputs['Is Diffuse Ray'],n.m2('GREATER_THAN',lp.outputs['Ray Depth'],1.5)),1:sh,2:q})
    return n.end(sh)

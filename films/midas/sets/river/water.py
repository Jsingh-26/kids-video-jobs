"""River water: sky reflection over a tinted, partly clear body; ripples from drifting noise; foam where told."""
import numpy as np, math, bpy
from util import *
def watermat(t_=0.,rip=1.,flow=(0,-1,0),deep=(.012,.022,.016),tint=(.55,.72,.62),clear=1.2,rough=.03,foam=False,refr=False,scale=1.,name='water',calm=1.,silt=.6):
    """attributes: depth (m of water under the surface), foam 0..1, calm 0..1 (1 = flat)"""
    t=mat(name); P=t.pos(); T=t.n('Value'); nd=T.node; nd.outputs[0].default_value=t_; ANIM.append(lambda x,nd=nd:setattr(nd.outputs[0],'default_value',x)); q=t.n('VectorMath',{0:P,1:t.scale(flow,t.mul(T,-.35))},operation='ADD'); q=t.scale(q,scale); X,Y,Z=t.sep(q); Q=t.xyz(X,Y,0); wrp=t.vm('ADD',Q,t.scale(t.noise(Q,.8,2,out=1),.5)); f=t.n('CameraData',out=2)
    a=t.noise(wrp,1.1,2,.5,.3,w=t.mul(T,.35)); b=t.noise(t.n('Mapping',{'Vector':wrp,'Scale':(1.,1.7,1),'Rotation':(0,0,.35)}),4.2,3,.55,.4,w=t.mul(T,.8)); c=t.noise(Q,17.,3,.6,.2,w=t.mul(T,1.8)); gust=t.map(t.noise(Q,.16,4,.55),.40,.62,.25,1.2); ca=t.attr('calm'); k=t.mul(gust,t.sub(1.,t.mul(ca,.92)))
    h=t.add(t.add(t.mul(a,.050),t.mul(b,.016)),t.mul(c,.0030)); nb=t.n('Bump',{'Height':t.mul(h,1/scale),'Distance':1.,'Strength':t.mul(k,min(1.,rip))},out=0)
    dep=t.attr('depth'); inc=t.m2('MAXIMUM',t.m2('ABSOLUTE',t.vm('DOT_PRODUCT',t.n('NewGeometry',out='Incoming'),(0,0,1),1)),.18); path=t.m2('DIVIDE',t.m2('MAXIMUM',dep,0.),t.m2('SQRT',t.sub(1.,t.mul(t.sub(1.,t.mul(inc,inc)),.565)))); tr=t.m2('EXPONENT',t.mul(path,-clear)); body=t.n('BsdfDiffuse',{0:t.mix(t.map(dep,.0,.5),t.mix(silt,deep,(.10,.085,.05)),deep)}); clearc=t.mix(tr,tint,(1,1,1))
    through=t.n('BsdfTransparent',{0:clearc}) if not refr else t.n('MixShader',{0:t.n('LightPath',out='Is Shadow Ray'),1:t.n('BsdfRefraction',{'Color':clearc,'IOR':1.333,'Roughness':0.,'Normal':nb}),2:t.n('BsdfTransparent',{0:clearc})})
    low=t.n('MixShader',{0:t.sub(1.,tr),1:through,2:body}); fr=t.n('Fresnel',{'IOR':1.333,'Normal':nb}); fr=t.mul(fr,t.sub(1.,t.n('LightPath',out='Is Shadow Ray'))); s=t.n('MixShader',{0:fr,1:low,2:t.n('BsdfGlossy',{'Color':(1,1,1),'Roughness':rough,'Normal':nb})})
    if foam:
        fo=t.attr('foam'); v=t.vor(t.vm('ADD',P,t.scale(t.noise(P,6,3,out=1),.10)),9.,'DISTANCE_TO_EDGE'); v2=t.vor(P,30.,'DISTANCE_TO_EDGE'); n=t.noise(P,7.,8,.7,.4); lace=t.m2('MAXIMUM',t.map(v,0,.12,1,0),t.mul(t.map(v2,0,.15,1,0),.75)); m=t.map(t.add(t.add(fo,t.mul(t.sub(n,.5),1.1)),t.mul(t.sub(lace,.5),.22)),.40,.86); fb=t.n('BsdfPrincipled',{'Base Color':(.80,.83,.82),'Roughness':.45,'Subsurface Weight':.0,'Normal':t.bump(t.add(n,t.mul(lace,.4)),.05,1.)}); s=t.n('MixShader',{0:t.mul(m,.92),1:s,2:fb})
    return t.end(s)

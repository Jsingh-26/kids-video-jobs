"""Cloth simulation of the sail in its own frame: x along the yard, y forward (belly), z up. Saves sail.npy [frame, vert, 3]."""
import bpy, numpy as np, math, sys
from cfg import *; from util import *
NA,NB=176,101; WH,WF=9.2,9.6; ZT,ZB=7.55,2.20; WARM=70
def yard_z(a): return ZT-.42*np.abs(a/4.9)**2.8
def boom_z(a): return ZB+.10*np.abs(a/4.9)**2
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    s=np.linspace(-.5,.5,NA); q=np.linspace(0,1,NB); S,Q=np.meshgrid(s,q,indexing='ij'); X=S*(WF+(WH-WF)*Q); zt=yard_z(X)-.10; zb=boom_z(X)+.12; Z=zb+(zt-zb)*Q; belly=1.35*np.sin(np.pi*np.clip(Q*.93+.03,0,1))**.8*(1-np.abs(2*S)**3.)
    P=np.stack([X,.05+belly,Z],-1).reshape(-1,3)
    r=np.random.default_rng(2); top=np.zeros((NA,NB)); sc_=np.zeros((NA,NB))
    top[:,-1]=1; k=[int(round(i)) for i in np.linspace(0,NA-1,19)]; top[k,0]=1; top[:,-1]=0; top[[int(round(i)) for i in np.linspace(0,NA-1,30)],-1]=1
    o=obj('sail',P,gridfaces(NA,NB)); g=o.vertex_groups.new(name='pin'); g.add([int(i) for i in np.nonzero(top.ravel())[0]],1.,'REPLACE')
    m=o.modifiers.new('c','CLOTH'); c=m.settings; c.quality=8; c.mass=.35; c.tension_stiffness=c.compression_stiffness=28; c.shear_stiffness=5; c.bending_stiffness=.14; c.tension_damping=c.compression_damping=9; c.shear_damping=6; c.bending_damping=.6; c.air_damping=1.2; c.vertex_group_mass='pin'; c.pin_stiffness=2.; c.shrink_min=-.032; m.collision_settings.use_collision=False
    m.point_cache.frame_start=1; m.point_cache.frame_end=WARM+NF+4; sc.frame_start,sc.frame_end=1,WARM+NF+4
    e=bpy.data.objects.new('wind',None); sc.collection.objects.link(e); bpy.context.view_layer.objects.active=e; e.select_set(True); bpy.ops.object.forcefield_toggle(); e.field.type='WIND'; e.rotation_euler=(-math.pi/2,0,math.radians(9)); e.location=(0,-20,5); e.field.flow=.6
    tb=bpy.data.objects.new('turb',None); sc.collection.objects.link(tb); bpy.context.view_layer.objects.active=tb; e.select_set(False); tb.select_set(True); bpy.ops.object.forcefield_toggle(); tb.field.type='TURBULENCE'; tb.field.size=2.2; tb.field.strength=34; tb.field.noise=.6; tb.field.flow=.3
    out=[]
    for f in range(1,WARM+NF+4):
        t=(f-WARM)/FPS; e.field.strength=165*(1+.20*math.sin(t*1.05+.5)+.08*math.sin(t*2.3+1)); tb.location=(t*1.5,t*4,0)
        sc.frame_set(f); ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a=np.empty(len(P)*3,np.float32); ev.data.vertices.foreach_get('co',a)
        if f>=WARM: out.append(a.reshape(-1,3))
    A=np.array(out); np.save('sail.npy',A); d=A.reshape(len(A),NA,NB,3); print(A.shape,'belly max',d[...,1].max(),'mean',d[...,1].mean(),'move/frame',np.linalg.norm(np.diff(A,axis=0),axis=-1).max())
if __name__=='__main__': main()

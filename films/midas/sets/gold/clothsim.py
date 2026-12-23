"""Makes cloth.npz: a linen cloth dropped on the table and pushed a little together, so real buckles form. usage: python clothsim.py cloth.npz"""
import bpy, sys, numpy as np
from util import *
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
LX,LY,nx,ny=1.02,.74,205,149
x=np.linspace(-LX/2,LX/2,nx); y=np.linspace(-LY/2,LY/2,ny); X,Y=np.meshgrid(x,y,indexing='ij'); p=np.stack([X,Y,0*X],-1).reshape(-1,3)
D=np.stack([noise3(p,4,3,2),noise3(p,4,4,2)],-1)*.018; p2=p.copy(); p2[:,0]*=.945; p2[:,1]*=.955; p2[:,:2]+=D; p0=p; p=p2; z=.004+.017*(noise3(p,6.5,1)+1)+.008*(noise3(p,13,2)+1); a=np.radians(-7); q=np.c_[p[:,0]*np.cos(a)-p[:,1]*np.sin(a)+.01,p[:,0]*np.sin(a)+p[:,1]*np.cos(a)-.03,z]
o=obj('cloth',q,gridfaces(nx,ny)); 
o.shape_key_add(name='start'); k=o.shape_key_add(name='rest'); k.data.foreach_set('co',(np.c_[p0[:,:2],0*p0[:,0]]).astype(np.float32).ravel()); k.value=0
t=obj('table',[[-.9,-.44,0],[.9,-.44,0],[.9,.6,0],[-.9,.6,0],[-.9,-.44,-.05],[.9,-.44,-.05],[.9,.6,-.05],[-.9,.6,-.05]],[[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]],smooth=False); m=t.modifiers.new('c','COLLISION'); t.collision.thickness_outer=.002; t.collision.cloth_friction=60
c=o.modifiers.new('cl','CLOTH'); s=c.settings; s.quality=6; s.mass=.25; s.tension_stiffness=20; s.compression_stiffness=20; s.shear_stiffness=8; s.bending_stiffness=.25; s.air_damping=3; s.rest_shape_key=k; c.collision_settings.distance_min=.002; c.collision_settings.use_self_collision=False; c.collision_settings.self_distance_min=.002
N=60; c.point_cache.frame_end=N
for f in range(1,N+1): sc.frame_set(f); print(f,flush=True)
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',v); v=v.reshape(-1,3)
print(v.min(0),v.max(0),np.percentile(v[:,2],[5,50,90,99])); np.savez_compressed(sys.argv[1],v=v.reshape(nx,ny,3).astype(np.float16 if 0 else np.float32),uv=np.stack([X,Y],-1).astype(np.float32))

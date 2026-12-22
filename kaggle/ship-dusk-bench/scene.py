# Stand-in for the shot: only its render weight matters (displaced hull, ocean mesh, translucent sail, ropes, dusk sky, mist, DOF, motion blur).
import bpy, math, sys, time, json, random
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
out=A[0]; W,H=int(A[1]),int(A[2]); SPP=int(A[3]); VOL=A[4]=='1'; DEV=A[5] if len(A)>5 else 'CPU'; FR=[int(x) for x in A[6].split(',')] if len(A)>6 else [24]
GPUI=int(A[7]) if len(A)>7 else -1
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
random.seed(3)
def mat(n): m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; return m,nt,nt.nodes['Principled BSDF'],nt.nodes['Material Output']
def noise(nt,scale,detail=8,vec=None,dim='NOISE'):
    t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail
    if vec: nt.links.new(vec,t.inputs['Vector'])
    return t
# wood
wood,nt,b,o=mat('wood'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,14,14)
nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); n1=noise(nt,2.2,12,mp.outputs[0]); n2=noise(nt,30,10,tc.outputs['Object'])
cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.012,.006,.003,1); cr.color_ramp.elements[1].color=(.16,.075,.032,1)
nt.links.new(n1.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs['Base Color']); nt.links.new(n2.outputs[0],b.inputs['Roughness'])
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.02; nt.links.new(n1.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
# sail (thin, lit through)
sail,nt,b,o=mat('sail'); tc=nt.nodes.new('ShaderNodeTexCoord'); w1=nt.nodes.new('ShaderNodeTexWave'); w1.inputs['Scale'].default_value=60; nt.links.new(tc.outputs['UV'],w1.inputs['Vector'])
b.inputs['Base Color'].default_value=(.62,.47,.29,1); b.inputs['Roughness'].default_value=.9
tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.75,.5,.25,1); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.45
nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs['Surface'])
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.004; nt.links.new(w1.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
rope,nt,b,o=mat('rope'); b.inputs['Base Color'].default_value=(.2,.13,.07,1); b.inputs['Roughness'].default_value=1
sea,nt,b,o=mat('sea'); b.inputs['Base Color'].default_value=(.006,.018,.024,1); b.inputs['Roughness'].default_value=.06; b.inputs['IOR'].default_value=1.33
tc=nt.nodes.new('ShaderNodeTexCoord'); n=noise(nt,9,14,tc.outputs['Object']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.03; bp.inputs['Strength'].default_value=.5; nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
ship=bpy.data.objects.new('ship',None); col.objects.link(ship)
def add(name,verts,faces,m,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update(); ob=bpy.data.objects.new(name,me); col.objects.link(ob); me.materials.append(m); ob.parent=ship
    if smooth: me.shade_smooth()
    return ob
L=7.5
def hull(u,v): # u -1..1 along, v 0..1 keel->sheer
    beam=2.3*(1-abs(u)**2.6)**.8+.06; sheer=1.25+1.5*abs(u)**3; keel=-.95+1.1*abs(u)**4
    a=v*math.pi/2; return Vector((u*L+.5*u*v*abs(u),beam*math.sin(a)**.8, keel+(sheer-keel)*(1-math.cos(a))**.85))
NP=11; NU=900
for side in (1,-1):
    for p in range(NP):
        vs=[];fs=[]
        for i in range(NU+1):
            u=-1+2*i/NU
            for j in range(9):
                t=j/8; q=hull(u,(p+t*.94+.03)/NP); g=.035*(1-abs(2*t-1)**8)
                q.y+=g; q.y+=.006*math.sin(i*.9+p*7)*math.sin(t*9); vs.append((q.x,q.y*side,q.z))
        for i in range(NU):
            for j in range(8): a=i*9+j; fs.append((a,a+1,a+10,a+9) if side<0 else (a+9,a+10,a+1,a))
        add(f'pl{side}{p}',vs,fs,wood)
def tube(pts,r,m,seg=8,twist=True):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for k,p in enumerate(pts): s.points[k].co=(*p,1)
    ob=bpy.data.objects.new('t',cu); col.objects.link(ob); ob.data.materials.append(m); ob.parent=ship
def ropeln(a,b,sag=.15,r=.022):
    a,b=Vector(a),Vector(b); n=260
    for s in range(3):
        P=[]
        for i in range(n+1):
            t=i/n; p=a.lerp(b,t); p.z-=sag*4*t*(1-t); ang=t*(b-a).length*34+s*2.094; p+=Vector((math.cos(ang),math.sin(ang),0))*r*.55; P.append(p)
        tube(P,r*.62,rope)
tube([(0,0,-.6+i*.2) for i in range(47)],.13,wood); tube([(0,-4.6+i*.2,8.0+.02*abs(i-23)) for i in range(47)],.085,wood); 
for y in (-4.4,-3,3,4.4): ropeln((0,y,8.1),(0,0,8.7),.02)
for x,y in ((-3,2),(-3,-2),(3,2),(3,-2),(-1.5,2.2),(-1.5,-2.2),(1.5,2.2),(1.5,-2.2)): ropeln((x,y,1.4),(0,0,8.6),.12)
ropeln((-7.6,0,2.8),(0,0,8.7),.2); ropeln((7.6,0,2.8),(0,0,8.7),.2); ropeln((.7,-4.3,2.4),(-5,-1.2,1.7),.3); ropeln((.7,4.3,2.4),(-5,1.2,1.7),.3)
N=260; vs=[];fs=[]
for i in range(N+1):
    for j in range(N+1):
        s,t=i/N,j/N; y=-4.4+8.8*s; z=2.4+5.55*t; bel=1.25*math.sin(math.pi*s)**.7*math.sin(math.pi*min(1,t*.9+.12)); x=bel+.05*math.sin(s*40+t*6)*(1-t)+.03*math.sin(s*90)*t; vs.append((x,y,z))
for i in range(N):
    for j in range(N): a=i*(N+1)+j; fs.append((a,a+1,a+N+2,a+N+1))
add('sail',vs,fs,sail)
ship.rotation_euler=(math.radians(-4),math.radians(2),math.radians(28))
ship.keyframe_insert('rotation_euler',frame=1); ship.rotation_euler=(math.radians(4),math.radians(-1.5),math.radians(29)); ship.keyframe_insert('rotation_euler',frame=48)
# sea: high-res near patch, coarser far patch
def ocean(name,size,rep,res,loc):
    me=bpy.data.meshes.new(name); me.from_pydata([(0,0,0)],[],[]); ob=bpy.data.objects.new(name,me); col.objects.link(ob); md=ob.modifiers.new('o','OCEAN')
    md.spatial_size=size; md.repeat_x=md.repeat_y=rep; md.resolution=md.viewport_resolution=res; md.wave_scale=.9; md.choppiness=1.1; md.wind_velocity=9; md.wave_alignment=.4; md.random_seed=2
    md.time=0; md.keyframe_insert('time',frame=1); md.time=2; md.keyframe_insert('time',frame=48); ob.location=loc; me.materials.append(sea); return ob
ocean('near',60,1,28,(0,0,-.1)); ocean('far',60,16,8,(0,0,-1.1))
# light
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; bg=nt.nodes['Background']; sky=nt.nodes.new('ShaderNodeTexSky')
types=[i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items]; print('SKY',types)
sky.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in types else types[0]
sky.sun_elevation=math.radians(3.5); sky.sun_rotation=math.radians(62); sky.sun_intensity=.6
nt.links.new(sky.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.35
if VOL:
    me=bpy.data.meshes.new('v'); s=140; me.from_pydata([(x*s,y*s,z) for x in(-1,1) for y in(-1,1) for z in(-3,14)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); ob=bpy.data.objects.new('mist',me); col.objects.link(ob)
    m=bpy.data.materials.new('mist'); m.use_nodes=True; nt=m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); v=nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=.0035; v.inputs['Anisotropy'].default_value=.6; nt.links.new(v.outputs[0],nt.nodes['Material Output'].inputs['Volume']); me.materials.append(m)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); col.objects.link(co); sc.camera=co; cam.lens=50; co.location=(-6,-23,2.1); d=Vector((0,0,3.6))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.dof.use_dof=True; cam.dof.focus_distance=23; cam.dof.aperture_fstop=2.8
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=10; c.transmission_bounces=6; c.volume_bounces=1
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.render.resolution_x,sc.render.resolution_y=W,H; sc.render.resolution_percentage=100; sc.render.fps=24; sc.render.use_persistent_data=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0
if DEV!='CPU':
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=DEV; p.get_devices(); g=[x for x in p.devices if x.type==DEV]
    for x in p.devices: x.use=False
    for k,x in enumerate(g): x.use=(GPUI<0 or k==GPUI)
    c.device='GPU'; print('DEVICES',[(x.name,x.type,x.use) for x in p.devices],flush=True)
tris=0
dg=bpy.context.evaluated_depsgraph_get()
for ob in dg.object_instances:
    if ob.object.type=='MESH': tris+=2*len(ob.object.data.polygons)
R=[]
for f in FR:
    sc.frame_set(f); sc.render.filepath=f'{out}_{f:04d}.png'; t=time.time(); bpy.ops.render.render(write_still=True); R.append({'frame':f,'s':round(time.time()-t,1)}); print('FRAME',R[-1],flush=True)
print('RESULT',json.dumps({'w':W,'h':H,'spp':SPP,'vol':VOL,'dev':DEV,'mtris':round(tris/1e6,2),'frames':R}),flush=True)

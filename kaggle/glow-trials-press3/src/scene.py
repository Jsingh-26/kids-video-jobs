"""Build everything and render. usage: scene.py OUT W H SPP FRAMES [key=value ...]   FRAMES: 24 or 1,5,9 or 1-192:4
serve=DIR deadline=EPOCH: ignore SPP and FRAMES order, take jobs from DIR instead (see final.py), so several cards can share one shot"""
import bpy, sys, math, time, json, numpy as np, os
from mathutils import Euler
from util import *; from cfg import *; import motion, hull, rig, crew, sea, sky, spray
def frames(s):
    o=[]
    for p in s.split(','):
        a,_,st=p.partition(':'); a,_,b=a.partition('-'); o+=range(int(a),int(b or a)+1,int(st or 1))
    return o
def main(argv):
    out,w,h,spp,fr=argv[0],int(argv[1]),int(argv[2]),int(argv[3]),frames(argv[4]); O=dict(a.split('=') for a in argv[5:]); q=float(O.get('mesh',1 if w>1000 else .6)); t0=time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=FPS; sc.frame_start,sc.frame_end=1,NF; mo=motion.ship_motion(); ship=bpy.data.objects.new('ship',None); sc.collection.objects.link(ship); ship.rotation_mode='ZXY'
    cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=LENS; cd.sensor_width=SENSOR; cd.clip_end=60000; cd.clip_start=.5; cam.rotation_mode='YXZ'; cd.dof.use_dof=True; cd.dof.focus_distance=DIST-1; cd.dof.aperture_fstop=float(O.get('fstop',9.0)); cd.dof.aperture_blades=9
    todo=sorted({k for f in fr for k in(f-1,f,f+1)})
    for f in todo:
        i=max(f,0); ship.location=(*SHIP0,mo['heave'][i]); ship.rotation_euler=Euler((mo['roll'][i],-mo['pitch'][i],HEAD+mo['yaw'][i]),'ZXY'); ship.keyframe_insert('location',frame=f); ship.keyframe_insert('rotation_euler',frame=f)
        x,y,z,pan,tilt,roll=(float(v) for v in motion.camera(f)); cam.location=(x,y,z); M=Euler((math.pi/2+tilt,0,-pan),'XYZ').to_matrix()@Euler((0,0,roll),'XYZ').to_matrix(); cam.rotation_euler=M.to_euler('YXZ',cam.rotation_euler); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
    spar=hull.build(ship); R=rig.Rig(ship,spar)
    if O.get('crew','1')=='1': crew.build(ship,spar)
    if crew.MEN: [crew.key(f,mo) for f in todo]
    S=sea.Sea(mo,int(820*q),int(3300*q)); SP=spray.Spray(mo,S.F); sky.world(float(O.get('sky',.12))); sky.coast()
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.use_denoising=O.get('dn','1')=='1'; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=8; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=24; c.sample_clamp_indirect=6; c.sample_clamp_direct=0; c.blur_glossy=.6; c.caustics_reflective=False
    r=sc.render; r.use_motion_blur=O.get('mb','1')=='1'; r.motion_blur_shutter=.4; r.resolution_x,r.resolution_y=w,h; r.resolution_percentage=100; r.use_persistent_data=False; r.film_transparent=False
    if 'crop' in O: a=[float(v) for v in O['crop'].split('/')]; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=a[0],a[1],1-a[3],1-a[2]
    sc.view_settings.view_transform='AgX'; sc.view_settings.look=O.get('look','AgX - Medium High Contrast'); sc.view_settings.exposure=float(O.get('ev',0)); r.image_settings.file_format='PNG'; exr=O.get('exr')
    dev=O.get('dev','CPU')
    if dev!='CPU' and O.get('engine')!='eevee':
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=dev; p.get_devices(); g=[x for x in p.devices if x.type==dev]
        for x in p.devices: x.use=False
        for k,x in enumerate(g): x.use=k==int(O.get('gpu',0))
        c.device='GPU'; c.denoising_use_gpu=O.get('dngpu','1')=='1'
    if O.get('exr')=='2': sc.view_layers[0].cycles.denoising_store_passes=True
    if O.get('engine')=='eevee':
        # laptop only (Kaggle's cards have no NVIDIA EGL): the same scene through EEVEE, a fraction of the time a frame
        sc.render.engine='BLENDER_EEVEE'; e=sc.eevee
        for k,v in (('taa_render_samples',int(O.get('esamples',64))),('use_raytracing',True),('ray_tracing_method','SCREEN'),('use_shadows',True),('shadow_ray_count',2),('shadow_step_count',8),('use_volumetric_shadows',True),('use_fast_gi',True),('fast_gi_method','GLOBAL_ILLUMINATION'),('use_overscan',True),('overscan_size',.03)):
            try: setattr(e,k,v)
            except Exception as x: print('eevee setting skipped',k,repr(x)[:120],flush=True)
    print('BUILT %.1fs'%(time.time()-t0),flush=True)
    def one(f,path):
        t=time.time(); S.fm.clear(); S.prepare([f]); S.set(f); R.set(f); SP.set(f); crew.set(f); sc.frame_set(f); c.seed=f; t1=time.time(); r.filepath=path+'.png'
        if exr:
            r.filepath=path+'.exr'
            if exr=='2': r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'
            else: r.image_settings.file_format='OPEN_EXR'
            r.image_settings.color_depth='16'
        bpy.ops.render.render(write_still=True)
        if not os.path.exists(r.filepath): raise RuntimeError('no picture written for frame %d'%f)
        print('FRAME',f,'set %.1fs render %.1fs'%(t1-t,time.time()-t1),flush=True); return t1-t,time.time()-t1
    if 'serve' not in O:
        for f in fr: one(f,f'{out}_{f:04d}')
        return
    D=O['serve']; end=float(O['deadline']); slow=0.; tag=O.get('gpu','0')     # DIR/jobs: lines "id frame samples"; claim one with an exclusive file
    while time.time()+slow<end and not os.path.exists(D+'/stop'):
        got=None
        for l in open(D+'/jobs').read().splitlines():
            i,f,n=l.split()
            if os.path.exists(f'{D}/{i}.claim'): continue
            try: h_=os.open(f'{D}/{i}.claim',os.O_CREAT|os.O_EXCL|os.O_WRONLY); os.write(h_,tag.encode()); os.close(h_)
            except FileExistsError: continue
            got=(i,int(f),int(n)); break
        if not got:
            if os.path.exists(D+'/closed'): break
            time.sleep(.5); continue
        i,f,n=got; c.samples=n; a_,b_=one(f,f'{D}/{i}'); slow=max(slow*.9,(a_+b_)*1.1); json.dump(dict(id=i,frame=f,spp=n,set=round(a_,1),render=round(b_,1),card=tag,at=round(time.time())),open(f'{D}/{i}.tmp','w')); os.replace(f'{D}/{i}.tmp',f'{D}/{i}.done')
main(sys.argv[1:])

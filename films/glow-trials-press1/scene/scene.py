"""Build everything and render. usage: scene.py OUT W H SPP FRAMES [key=value ...]   FRAMES: 24 or 1,5,9 or 1-192:4
Options added for the Kaggle trials (Dec 22): ship=0 hides the ship and everything on it (sea, wake and sky stay, for plates);
dngpu=0 runs the OIDN denoiser on the CPU; mist=START/DEPTH sets the mist pass range in metres (default 20/1500);
skip=1 leaves out frames whose file already exists (resume after a stop). Sun and sky come from the environment (cfg.py)."""
import bpy, sys, math, time, json, numpy as np, os
from mathutils import Euler
from util import *; from cfg import *; import motion, hull, rig, crew, sea, sky
def frames(s):
    o=[]
    for p in s.split(','):
        a,_,st=p.partition(':'); a,_,b=a.partition('-'); o+=range(int(a),int(b or a)+1,int(st or 1))
    return o
def main(argv):
    out,w,h,spp,fr=argv[0],int(argv[1]),int(argv[2]),int(argv[3]),frames(argv[4]); O=dict(a.split('=') for a in argv[5:]); q=float(O.get('mesh',1 if w>1000 else .6)); t0=time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=FPS; sc.frame_start,sc.frame_end=1,NF; mo=motion.ship_motion(); ship=bpy.data.objects.new('ship',None); sc.collection.objects.link(ship); ship.rotation_mode='ZXY'
    cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=LENS; cd.sensor_width=SENSOR; cd.clip_end=60000; cd.clip_start=.5; cam.rotation_mode='YXZ'; cd.dof.use_dof=True; cd.dof.focus_distance=DIST-1; cd.dof.aperture_fstop=float(O.get('fstop',5.0)); cd.dof.aperture_blades=9
    todo=sorted({k for f in fr for k in(f-1,f,f+1)})
    for f in todo:
        i=max(f,0); ship.location=(*SHIP0,mo['heave'][i]); ship.rotation_euler=Euler((mo['roll'][i],-mo['pitch'][i],HEAD+mo['yaw'][i]),'ZXY'); ship.keyframe_insert('location',frame=f); ship.keyframe_insert('rotation_euler',frame=f)
        x,y,z,pan,tilt,roll=(float(v) for v in motion.camera(f)); cam.location=(x,y,z); M=Euler((math.pi/2+tilt,0,-pan),'XYZ').to_matrix()@Euler((0,0,roll),'XYZ').to_matrix(); cam.rotation_euler=M.to_euler('YXZ',cam.rotation_euler); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
    spar=hull.build(ship); R=rig.Rig(ship,spar)
    if O.get('crew','1')=='1': crew.build(ship,spar)
    S=sea.Sea(mo,int(820*q),int(3300*q)); S.prepare(fr); sky.world(float(O.get('sky',.12))); sky.coast()
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.use_denoising=O.get('dn','1')=='1'; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=8; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=24; c.sample_clamp_indirect=6; c.sample_clamp_direct=0; c.blur_glossy=.6; c.caustics_reflective=False
    r=sc.render; r.use_motion_blur=O.get('mb','1')=='1'; r.motion_blur_shutter=.4; r.resolution_x,r.resolution_y=w,h; r.resolution_percentage=100; r.use_persistent_data=False; r.film_transparent=False
    if 'crop' in O: a=[float(v) for v in O['crop'].split('/')]; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=a[0],a[1],1-a[3],1-a[2]
    sc.view_settings.view_transform='AgX'; sc.view_settings.look=O.get('look','AgX - Medium High Contrast'); sc.view_settings.exposure=float(O.get('ev',0)); r.image_settings.file_format='PNG'; exr=O.get('exr','0')=='1'
    dev=O.get('dev','CPU')
    if dev!='CPU':
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=dev; p.get_devices(); g=[x for x in p.devices if x.type==dev]
        for x in p.devices: x.use=False
        for k,x in enumerate(g): x.use=k==int(O.get('gpu',0))
        c.device='GPU'
    if O.get('ship','1')=='0':
        hid=list(ship.children_recursive)
        for o in hid: o.hide_render=True
        print('SHIP HIDDEN',len(hid),'objects',flush=True)
    if 'dngpu' in O: c.denoising_use_gpu=O['dngpu']=='1'
    ms=[float(v) for v in O.get('mist','20/1500').split('/')]; sc.world.mist_settings.start,sc.world.mist_settings.depth=ms[0],ms[1]; sc.world.mist_settings.falloff='LINEAR'
    if O.get('mask')=='1':
        for o in ship.children_recursive: o.pass_index=1
        bpy.context.view_layer.use_pass_object_index=True
    bpy.context.view_layer.use_pass_z=True; bpy.context.view_layer.use_pass_mist=True
    if exr: r.image_settings.color_depth='16'; r.image_settings.file_format='OPEN_EXR'; r.image_settings.media_type='MULTI_LAYER_IMAGE'   # once: after this the format reads OPEN_EXR_MULTILAYER
    print('BUILT %.1fs'%(time.time()-t0),flush=True)
    for f in fr:
        if O.get('skip')=='1' and os.path.exists(f'{out}_{f:04d}.'+('exr' if exr else 'png')): print('FRAME',f,'exists, skipped',flush=True); continue
        t=time.time(); S.set(f); R.set(f)
        for o in ship.children_recursive:   # the ropes object is made by the first R.set, after the build
            if O.get('ship','1')=='0': o.hide_render=True
            if O.get('mask')=='1': o.pass_index=1
        sc.frame_set(f); t1=time.time(); r.filepath=f'{out}_{f:04d}.png'
        if exr: r.filepath=f'{out}_{f:04d}.exr'
        bpy.ops.render.render(write_still=True); print('FRAME',f,'set %.1fs render %.1fs'%(t1-t,time.time()-t1),flush=True)
        S.fm.pop(f,None)
main(sys.argv[1:])

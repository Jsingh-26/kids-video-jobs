"""SKYSEA: python scene.py OUT.png --cam sea|shore|ship30|crete --light dawn|morning|noon|golden|dusk [--phase early|full|late] [--lightning 0..3] [--time T] [--ship] [--island none|thera|crete] [--w --h --spp --exr --dev --threads --crop x0,x1,y0,y1 --frame N --lens mm --ev stops --q mesh]"""
import bpy, sys, math, time, os, argparse, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from util import *; from cfg import *
def gpu(dev,idx=None):
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=dev; p.get_devices(); g=[x for x in p.devices if x.type==dev]
    for x in p.devices: x.use=x.type==dev
    bpy.context.scene.cycles.device='GPU'
ORDER=['dawn','morning','noon','golden','dusk','erupt','late','crmorn','crdawn']       # keeps the sea of each light state where it was
def IX(n): return ORDER.index(n) if n in ORDER else {'seamorn':1,'covedawn':0}[n]
def main():
    A=argparse.ArgumentParser(); a=A.add_argument; a('out'); a('--cam',default='sea'); a('--light',default='golden'); a('--state',default=''); a('--island',default='none'); a('--w',type=int,default=1280); a('--h',type=int,default=720); a('--spp',type=int,default=48); a('--exr',action='store_true'); a('--dev',default='CPU'); a('--threads',type=int,default=2); a('--crop'); a('--frame',type=float,default=1); a('--frames',help='first,last[,step]: a moving sequence in one go; OUT gets _0001 and so on'); a('--lens',type=float); a('--ev',type=float,default=0); a('--q',type=float); a('--grain',type=float,default=0.); a('--noclouds',action='store_true'); a('--nocumulus',action='store_true',help='no longer needed: the small clouds are gone'); a('--phase',default='',help='early, full (no collar), ring (full with the low white steam and surge collar, from shot 5-19 on), late'); a('--stern',action='store_true',help='dark rail of our own boat, out of focus'); a('--bolt',type=int,default=0,help='which flash: 0, 1 or 2'); a('--lightning',type=float,nargs='?',const=1.,default=0.); a('--time',type=float,default=0.,help='time-lapse of the ash cloud'); a('--colw',type=int,help='width of the baked cloud picture'); a('--colwin',help='az0,az1,el0,el1 degrees: bake only this part, for long lenses'); a('--tilt',type=float,default=0.,help='degrees up'); a('--pan',type=float,default=0.,help='degrees right'); a('--ship',nargs='?',const='110',default='',help='distance in m[,degrees right[,heading]]'); a('--nodenoise',action='store_true',help='now the normal case'); a('--denoise',action='store_true',help='clean the sea too: smears small waves, only for quick looks'); a('--fstop',type=float); a('--save',default=''); O=A.parse_args()
    import ocean, sky, post, column, shore, land
    t0=time.time(); C=CAMS[O.cam]; ln=ALIAS.get((O.cam,O.light),O.light); ph=O.phase or O.state or ('late' if ln=='late' else 'full'); ln='late' if ph=='late' and O.cam=='ship30' else ln; L=LIGHTS[ln]; q=O.q or (1. if O.w>1000 else .6); lens=O.lens or C['lens']
    sky.bake(ln); colp=bolt=None; cw=tuple(float(v) for v in O.colwin.split(',')) if O.colwin else None
    if C.get('col'):
        W=cw or column.window(C['col'],ph); need=O.colw or int(max(O.w,O.h)*1.5*(W[1]-W[0])/(2*math.degrees(math.atan(18/lens)))/(1.35 if lens<28 else 1.)); colp,bolt=column.bake(C['col'],ln,ph,min(need,8000),cw,O.time,O.lightning,threads=O.threads,lseed=O.bolt)
    ocean.tune(L['sea']); import sea
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=lens; cd.sensor_width=36.; cd.clip_end=3e5; cd.clip_start=.05; ar=O.h/O.w
    if ar>1: cd.sensor_fit='HORIZONTAL'
    vf=ar*36/lens; cd.shift_y=0; cam.location=(0,0,C['h']); tilt=math.atan((.5-C['horizon'])*vf); 
    if O.cam=='ship30': cam.rotation_euler=(math.pi/2+tilt+math.radians(O.tilt),math.radians(-.8),-math.radians(O.pan))
    else: cam.rotation_euler=(math.pi/2+math.radians(O.tilt),0,-math.radians(O.pan)); cd.shift_y=(.5-C['horizon'])*ar if ar<=1 else (.5-C['horizon'])*ar        # keep the horizon dead level and verticals straight
    if O.cam in('shore','crete','cove'): cd.dof.use_dof=True; cd.dof.focus_distance=9. if O.cam=='shore' else 45.; cd.dof.aperture_fstop=O.fstop or (8. if O.cam!='crete' else 2.)
    if O.stern: cd.dof.use_dof=True; cd.dof.focus_distance=60.; cd.dof.aperture_fstop=O.fstop or 2.; import ship; ship.rail()
    fov=2*math.degrees(math.atan(18/lens))+ (14 if O.cam=='ship30' else 0); ground=foamf=surf=pum=E=None; shore.RAFT_DY=8.6 if O.cam=='pumice' else 0.; shore.WAVE=.30 if O.cam=='cove' else 1.
    if O.cam=='shore': ground,foamf,surf=shore.rocks(q)
    if O.cam in('crete','cove'): ground,foamf,surf=shore.beach(q)
    bot=math.atan(C['horizon']*vf) if O.cam!='ship30' else math.atan(.5*vf)-tilt; R0=max(1.2,C['h']/math.tan(bot)*.72)
    if O.cam in('crete','cove'): R0=8.2
    S=sea.Sea(fov,int((1000 if fov>60 else 820)*q),int((3000 if lens>40 else 2200)*q),R0=R0,haze=L['haze'],ground=ground,foamf=foamf,surf=surf,h=C['h'],caps=0. if O.cam in('shore','crete','cove') else 1.,raft=shore.raft if O.cam in('ship30','pumice') and ph!='early' else None); S.set(O.frame+FPS*31.7*IX(ln))
    if O.cam in('ship30','pumice') and ph!='early': pum=shore.pumice(S,t_of(O.frame+FPS*31.7*IX(ln)),int(15000*q),**(dict(near=1.) if O.cam=='pumice' else {}))
    if O.ship:
        import ship; v=[float(i) for i in O.ship.split(',')]; tt=t_of(O.frame+FPS*31.7*IX(ln)); E=ship.build(); cc,dd=ship.place(E,S,tt,*v,t0=t_of(1+FPS*31.7*IX(ln))); S.foamf=ship.wake(cc,dd); S.set(O.frame+FPS*31.7*IX(ln))
    col=(colp,*W) if colp else None
    info=sky.world(ln,col=col,cloud=0. if O.noclouds else 1.,bolt=(bolt,*W) if bolt else None,flash=O.lightning)
    if O.cam in('ship30','pumice') and O.island=='none' and ph!='late': O.island='thera'       # late on, the island is lost in the ash
    if O.island!='none': land.far(O.island,L,az=3. if O.island=='thera' and O.cam!='ship30' else 0.,D=30000. if O.cam in('ship30','pumice') else None,name=ln)
    if O.cam=='cove': land.headland(L,ln)
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=O.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.adaptive_min_samples=max(12,O.spp//2); c.use_denoising=O.denoise and not O.nodenoise; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=8; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=4; c.transparent_max_bounces=96; c.sample_clamp_indirect=6*float(np.dot(info['avg'],sky.LUM)); c.sample_clamp_direct=0; c.blur_glossy=.6; c.caustics_reflective=False; c.caustics_refractive=False
    r=sc.render; r.resolution_x,r.resolution_y=O.w,O.h; r.resolution_percentage=100; r.threads_mode='FIXED'; r.threads=O.threads; crop=None
    if O.dev!='CPU': gpu(O.dev)
    if O.crop: x0,x1,y0,y1=(float(v) for v in O.crop.split(',')); r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,1-y1,1-y0
    if O.exr:
        vl=sc.view_layers[0]; vl.use_pass_z=True; vl.use_pass_normal=True; vl.use_pass_diffuse_color=True; vl.use_pass_mist=True; sc.world.mist_settings.start=2; sc.world.mist_settings.depth=9000
    off=FPS*31.7*IX(ln)
    def shot(f,out):
        r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; tmp=os.path.abspath(out)+f'.{os.getpid()}.tmp.exr'; r.filepath=tmp; print('BUILT %.1fs'%(time.time()-t0),flush=True); t1=time.time(); bpy.ops.render.render(write_still=True); print('RENDER %.1fs'%(time.time()-t1),flush=True)
        if O.exr: s=r.image_settings; s.media_type='MULTI_LAYER_IMAGE'; s.file_format='OPEN_EXR_MULTILAYER'; s.color_depth='16'; bpy.data.images['Render Result'].save_render(os.path.splitext(os.path.abspath(out))[0]+'.exr',scene=sc); s.media_type='IMAGE'
        a=sky.pixels(tmp)[...,:3].copy(); bpy.data.images.remove(bpy.data.images[os.path.basename(tmp)]) if os.path.basename(tmp) in bpy.data.images else None; os.remove(tmp)
        # exposure: a fixed number per light state, set from the sky and sun, so crops and frames match
        if not O.crop:      # the last row of water against the sky: soften it by about a pixel, as air and lens do
            from scipy.ndimage import gaussian_filter1d; H_,W_=a.shape[:2]; k=H_/720.; b=gaussian_filter1d(a,1.1*k,axis=0); y0=C['horizon']*H_-1.; roll=math.tan(math.radians(.8))*(np.arange(W_)-W_/2) if O.cam=='ship30' else 0*np.arange(W_)
            if O.cam=='ship30': y0=H_/2-math.tan(tilt+math.radians(O.tilt))*lens/36*W_
            m=np.exp(-((np.arange(H_)[:,None]-y0+roll[None])/(2.2*k))**4)[...,None].astype(np.float32); a=a*(1-m)+b*m
        g=float(np.dot(info['avg'],sky.LUM))*math.pi+info['Es']*max(info['S'][2],0)*.6; g/=math.pi; ev=math.log2(L['key']/g)+L['ev']+C.get('ev',0)+O.ev
        s=r.image_settings; post.save(post.finish(a*2**ev,int(f),sat=L['sat'],grain=O.grain,wb=L['wb'],bloom=.55,glint=L.get('glint')),out,L['look']); print('ev %.2f total %.1fs'%(ev,time.time()-t0),out,flush=True)
    if not O.frames: return shot(O.frame,O.out)
    fr=[int(v) for v in O.frames.split(',')]; b_,e_=os.path.splitext(O.out)
    for f in range(fr[0],fr[1]+1,fr[2] if len(fr)>2 else 1):
        out='%s_%04d%s'%(b_,f,e_)
        if os.path.exists(out): continue
        if E: cc,dd=ship.place(E,S,t_of(f+off),*v,t0=t_of(1+off)); S.foamf=ship.wake(cc,dd)
        S.set(f+off); pum and pum(t_of(f+off)); sc.cycles.seed=f; bpy.context.view_layer.update(); shot(f,out)
if __name__=='__main__': main()

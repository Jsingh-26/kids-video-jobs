"""Pactolus river set. usage: scene.py OUT.png CAMERA W H SPP [key=val ...]
cameras: reeds hole source hillside goldsand dusk tmolus reedtops ground meadow sprouts goldmacro
camera keys: sprouts stage=shoots|young; tmolus cloud=on|lifted|none; ground gold=none|pebble|clod; source, hillside, goldsand, dusk old=1 (first version)
keys: t=seconds (wind and water) wind=0..2 seed= exr=1 (also OUT.exr, multilayer: clean + noisy beauty, depth, mist, albedo, normal) frames=a-b or a-b:step (clip at 24 fps from t: OUT_0001.png ...; the place is built once) dev=CPU|OPTIX|CUDA gpu=0 threads=2 crop=x0/x1/y0/y1 (0..1 from top left) time=SECONDS (stop sampling after that long) noise=.012 (adaptive threshold) ev= look= raw=1 (skip the finishing pass) blend=FILE (save .blend)"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, time, numpy as np
def main(a):
    out,c,w,h,spp=os.path.abspath(a[0]),a[1],int(a[2]),int(a[3]),int(a[4]); O=dict(x.split('=',1) for x in a[5:]); t0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    import scenes, scenes2, scenes3, scenes4, scenes5, post, util
    {'reeds':scenes.bank,'hole':lambda O:scenes.bank(O,True),'hillside':lambda O:(scenes if O.get('old')=='1' else scenes3).hillside(O),'dusk':scenes.dusk,'source':lambda O:(scenes2 if O.get('old')=='1' else scenes4).source(O),'goldsand':scenes2.goldsand,'tmolus':scenes3.tmolus,'reedtops':scenes4.reedtops,'ground':scenes4.ground,'meadow':scenes5.meadow,'sprouts':lambda O:scenes.bank(O,True,O.get('stage','shoots')),'goldmacro':lambda O:scenes2.goldsand(O,True)}[c](O)
    sc.render.engine='CYCLES'; y=sc.cycles; y.samples=spp; y.use_adaptive_sampling=O.get('adapt','1')=='1'; y.adaptive_threshold=float(O.get('noise',.012)); y.use_denoising=True; y.denoiser='OPENIMAGEDENOISE'; y.denoising_input_passes='RGB_ALBEDO_NORMAL'; y.max_bounces=6; y.diffuse_bounces=2; y.glossy_bounces=3; y.transmission_bounces=5; y.transparent_max_bounces=16; y.sample_clamp_indirect=5; y.sample_clamp_direct=60; y.blur_glossy=.5; y.caustics_reflective=False; y.caustics_refractive=False; y.seed=int(O.get('seed',0)); y.time_limit=float(O.get('time',0))
    r=sc.render; r.resolution_x,r.resolution_y=w,h; r.resolution_percentage=100; r.threads_mode='FIXED'; r.threads=int(O.get('threads',2)); vl=sc.view_layers[0]; vl.use_pass_z=True; vl.use_pass_mist=True; vl.cycles.denoising_store_passes=O.get('exr')=='1'
    if 'crop' in O: q=[float(v) for v in O['crop'].split('/')]; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=q[0],q[1],1-q[3],1-q[2]
    if O.get('dev','CPU')!='CPU':
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=O['dev']; p.get_devices(); g=[x for x in p.devices if x.type==O['dev']]
        for x in p.devices: x.use=False
        for k,x in enumerate(g): x.use=k==int(O.get('gpu',0))
        y.device='GPU'
    if 'blend' in O: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(O['blend']))
    t1=time.time(); print('BUILT %.1fs'%(t1-t0),flush=True); base0,ext=os.path.splitext(out); fr=[None]
    if 'frames' in O: p,_,q=O['frames'].partition('-'); q,_,st=q.partition(':'); fr=range(int(p),int(q or p)+1,int(st or 1))
    for f in fr:
        t1=time.time(); base=base0 if f is None else f'{base0}_{f:04d}'
        if f is not None:
            for g in util.ANIM: g(float(O.get('t',0))+(f-1)/24.)
        s=r.image_settings; s.file_format='OPEN_EXR'; s.color_depth='32'; r.filepath=base+'_lin.exr'; ts=time.time(); bpy.ops.render.render(write_still=True); t2=time.time()
        if O.get('exr')=='1': s.media_type='MULTI_LAYER_IMAGE'; s.file_format='OPEN_EXR_MULTILAYER'; s.color_depth='32'; s.exr_codec='ZIP'; bpy.data.images['Render Result'].save_render(base+'.exr',scene=sc); s.media_type='IMAGE'
        ev=float(O.get('ev',EV.get(c,0))); look=O.get('look','AgX - Medium High Contrast'); im=post.load(base+'_lin.exr')
        if O.get('raw')=='1': post.save(im*2**ev,base+ext,look)
        else: post.save(post.finish(im,f or 1,ev=ev,sat=float(O.get('sat',1.10)),grain=.012,bloom=float(O.get('bloom',.55))),base+ext,look)
        os.remove(base+'_lin.exr'); print('RENDER %s %dx%d %dspp build %.0fs move %.0fs render %.0fs'%(c,w,h,spp,ts-t0 if f is None else 0,ts-t1,t2-ts),flush=True)
EV=dict(reeds=-.08,hole=0.,source=.1,hillside=.22,goldsand=.18,dusk=.35,tmolus=.18,reedtops=-.05,ground=.1,meadow=.12,sprouts=.05,goldmacro=.95)
if __name__=='__main__': main(sys.argv[1:])

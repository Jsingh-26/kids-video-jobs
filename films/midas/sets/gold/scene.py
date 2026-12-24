"""The golden breakfast: build everything, render one camera.
usage: python scene.py OUT.png CAMERA[,CAMERA..] W H SPP [gild=0..1[,..]] [others=0..1] [wood=] [cloth=] [jar=] [exr=1] [dev=CPU|OPTIX] [gpu=0] [seed=1] [threads=2] [crop=x0/x1/y0/y1] [ev=] [fstop=]
CAMERA: cup loaf grapes rose reed coin table cuptop shears cap clothmacro crumbs seat door apple potato   (grapes=old: the first bunch)"""
import bpy, sys, os, math, time, resource, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from util import *; import things, room, gold, post, bread, dress, cap as capm, barber, views
AT=dict(loaf=(.0,.055,.0022),cup=(-.275,.070,.0022),grapes=(.235,-.040,.0022),rose=(-.120,-.205,.0022),coin=(.112,-.232,.0022),reed=(.285,.255,.0022))
YAW=dict(loaf=0.,cup=.22,grapes=.25,rose=.0,coin=0.,reed=0.)
FEET=[(.0,.055,.085),(-.275,.070,.036),(.225,-.045,.055),(.285,.255,.036),(.114,-.222,.062),(-.13,-.18,.05)]
# name: point looked at, distance, azimuth (degrees, + = camera moved left), elevation, lens mm, f-stop, focus point
CAMS=dict(cup=((-.270,.070,.058),.80,5.,12.,90,8.,(-.265,.015,.085)),
 loaf=((-.010,.030,.050),.90,7.,14.5,90,8.,(-.03,-.050,.07)),
 grapes=((.250,-.035,.036),.72,-8.,14.,95,9.,(.235,-.080,.045)),
 rose=((-.140,-.206,.027),.50,8.,15.,95,9.5,(-.175,-.245,.026)),
 reed=((.262,.255,.478),1.32,-1.5,1.5,85,4.5,(.245,.245,.42)),
 coin=((.114,-.231,.0125),.385,5.,21.,100,11.,(.109,-.241,.016)),
 coin2=((.060,-.222,.004),.56,4.,24.,100,9.,(.125,-.215,.012)),
 cuptop=((-.276,.066,.0835),.50,-4.,56.,100,5.6,(-.276,.050,.0835)),
 shears=((.022,-.185,.010),.80,3.,33.,85,8.,(.02,-.215,.022)),
 cap=((.045,.05,.108),1.50,-2.,5.,70,4.,(-.02,-.095,.10)),
 clothmacro=((-.072,-.072,.007),.335,6.,20.,100,9.,(-.072,-.094,.003)),
 crumbs=((-.104,-.070,.0165),.40,8.,21.,100,8.,(-.118,-.082,.012)),
 seat=((.035,.120,.095),1.02,1.5,16.,35,5.6,(.0,-.02,.04)),
 door=((1.02,6.33,.27),3.85,-4.,4.,28,8.,(.6,6.2,.4)),
 apple=((.140,-.085,.036),.74,-4.,12.,95,8.,(.098,-.140,.045)),
 potato=((-.092,.000,.030),.96,2.,17.,70,8.,(-.112,-.085,.035)),
 table=((.012,.010,.152),1.30,2.5,14.,46,7.,(.0,-.05,.05)))
NEW=dict(loaf=dress.loaf,clothmacro=lambda O,q:dress.loaf(O,q,True),coin=dress.coin,cap=lambda O,q:capm.build(O,q),shears=barber.build,crumbs=views.crumbs,seat=views.seat,door=views.door,apple=views.appleview,potato=views.potatoview,grapes=views.grapesview)
def aim(cam,name,O):
    to,dist,az,el,lens,fs,fo=CAMS[name]; az,el=math.radians(az),math.radians(el); to=Vector(to); p=to+dist*Vector((-math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); d=(to-p).normalized(); cd=cam.data; cam.location=p; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cd.lens=lens; cd.clip_start=.02; cd.dof.use_dof=O.get('dof','1')=='1'; cd.dof.focus_distance=(Vector(fo)-p).dot(d); cd.dof.aperture_fstop=float(O.get('fstop',fs)); cd.dof.aperture_blades=9; cd.dof.aperture_rotation=.3
def setgold(camn,g,O):
    """who is gold in this picture: the camera's own object by g; in 'table' everything but the loaf"""
    ot=float(O.get('others',0)); tab=camn in('table','seat'); allg=camn=='seat'; camn=dict(cuptop='cup',crumbs='loaf').get(camn,camn); amt={k:(g if (k==camn or (tab and (allg or k!='loaf'))) else ot) for k in AT}; amt['door']=amt['apple']=g; amt['jar']=float(O.get('jar',g if tab else 0)); amt['cloth']=float(O.get('cloth',g if tab and not allg else 0)); amt['wood']=float(O.get('wood',0)); amt['lamp']=0.; amt['coin']=1. if (camn=='coin' and O.get('dress')!='old') else amt['coin']
    for m in bpy.data.materials:
        if not m.node_tree: continue
        for x in m.node_tree.nodes:
            if x.name.startswith('GILD_'): x.outputs[0].default_value=amt.get(x.name[5:].split('.')[0],g)
def main(argv):
    out,cams,w,h,spp=argv[0],argv[1].split(','),int(argv[2]),int(argv[3]),int(argv[4]); O=dict(a.split('=') for a in argv[5:]); 'reed' in cams and O.setdefault('door','3.0'); t0=time.time(); gs=[float(x) for x in O.get('gild','.5').split(',')]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; gold.GOLDTREE=None; q=float(O.get('mesh',1.)); only=O['only'].split('/') if 'only' in O else list(AT)
    def build(cn):
        """loaf, clothmacro, coin, cap ... have a dressing of their own; dress=old brings back the first linen table for loaf and coin"""
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        for col in(bpy.data.meshes,bpy.data.materials,bpy.data.lights,bpy.data.worlds):
            for x in list(col): col.remove(x)
        gold.GOLDTREE=None; things.CL=None; mine=NEW.get(cn) if O.get('dress')!='old' and not(cn=='grapes' and O.get('grapes')=='old') else None
        if mine: mine(O,q); return
        room.build(O); room.table(0); things.CL=room.cloth(0,FEET)
        if O.get('dress')!='old' and 'wood' not in O: dress.boards_old(dust=.2)
        for k in only:
            if k=='coin' and O.get('dress')!='old' and 'only' not in O: continue          # the old lump and flakes stay out of the breakfast
            (bread.loaf if k=='loaf' and O.get('dress')!='old' else getattr(things,k))(AT[k],YAW[k],0,q)
        if cn=='cuptop' and O.get('time')!='evening': dress.winref((-.276,.066,.0835),-4.,56.)
        if O.get('time')=='evening': dress.evening(.10); dress.hanging((-.300,.355,.505),float(O.get('lamp',5.))) if cn=='cuptop' else dress.lampprop((.06,.245,.0),1,1.25,-1.25,power=float(O.get('lamp',4.)))
    def group(cn): return cn if (cn in NEW and O.get('dress')!='old' and not(cn=='grapes' and O.get('grapes')=='old')) or cn=='cuptop' else 'table'
    now=None
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=float(O.get('at',.05)); c.adaptive_min_samples=min(spp,8); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'; c.seed=int(O.get('seed',1)); c.max_bounces=7; c.diffuse_bounces=2; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=16; c.sample_clamp_indirect=float(O.get('clamp',5)); c.sample_clamp_direct=0; c.blur_glossy=float(O.get('blurg',.8)); c.caustics_reflective=O.get('caust','1')=='1'; c.caustics_refractive=False
    r=sc.render; r.threads_mode='FIXED'; r.threads=int(O.get('threads',2)); r.resolution_x,r.resolution_y=w,h; r.resolution_percentage=100; r.use_persistent_data=O.get('keep','0')=='1'
    if 'crop' in O: a=[float(v) for v in O['crop'].split('/')]; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=a[0],a[1],1-a[3],1-a[2]
    vl=sc.view_layers[0]; vl.use_pass_z=True; a=vl.aovs.add(); a.name='front'; a.type='COLOR'; dev=O.get('dev','CPU')
    if dev!='CPU':
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=dev; pr.get_devices(); gp=[x for x in pr.devices if x.type==dev]
        for x in pr.devices: x.use=False
        for k,x in enumerate(gp): x.use=k==int(O.get('gpu',0))
        c.device='GPU'
    r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='ZIP'
    for cn in cams:
        if group(cn)!=now:
            t1=time.time(); build(cn); now=group(cn); cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; print('BUILT %s %.1fs'%(now,time.time()-t1),flush=True)
        aim(cam,cn if not(cn=='coin' and O.get('dress')!='old') else 'coin2',O)
        for g in gs:
            many=len(cams)*len(gs)>1; ot=out.replace('.png','_%s_g%03d.png'%(cn,round(g*100))) if many else out; ex=os.path.abspath(ot[:-4]+'.exr'); setgold(cn,g,O); r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='ZIP'; r.filepath=ex; t=time.time(); u0=resource.getrusage(resource.RUSAGE_SELF).ru_utime; bpy.ops.render.render(write_still=True); print('RENDER %s gild %.2f: %.1fs (cpu %.0fs)'%(cn,g,time.time()-t,resource.getrusage(resource.RUSAGE_SELF).ru_utime-u0),flush=True)
            r.image_settings.media_type='IMAGE'; post.save(post.finish(post.load(ex),int(O.get('seed',1)),ev=float(O.get('ev',.0)),sat=float(O.get('sat',1.06)),grain=.012,bloom=float(O.get('bloom',.8))),ot,O.get('look','AgX - Medium High Contrast'))
            if O.get('exr','0')!='1': os.remove(ex)
if __name__=='__main__': main(sys.argv[1:])

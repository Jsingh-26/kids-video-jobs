#!/usr/bin/env python3
"""Renders the pictures a "multi-key" shot needs: one of our sets (scene.py), one camera path, the scene built once.
    python render_keys.py path.json OUTDIR [--dev CPU|OPTIX|CUDA] [--spp 32] [--w 1920 --h 1080] [--threads 4] [--sets DIR] [--at 0.25,0.5] [--only 0-3,7] [--time 11000] [--raw]
Writes OUTDIR/keys.json + k00.png k00.exr (+ k00_air.exr) ... Finished pictures are skipped, so just start it again after a cut. --at renders extra true pictures at path positions 0..1
(tNNNN.png, for checking). --time: stop cleanly after so many seconds. The path file is described in SCHEMA.md ("path"). The set files are not touched: their own code builds, lights, renders
and finishes every picture; this script only stands between it and Blender's render call."""
import sys,os,json,time,ast,io,math,shutil,argparse,builtins,glob
HERE=os.path.dirname(os.path.abspath(__file__))
ap=argparse.ArgumentParser(); A=ap.add_argument
A('path'); A('out'); A('--dev',default='CPU'); A('--spp',type=int,default=32); A('--w',type=int,default=1920); A('--h',type=int,default=1080); A('--threads',type=int,default=4); A('--sets',default=os.path.join(HERE,'..','sets')); A('--at',default=''); A('--only',default=''); A('--time',type=float,default=0); A('--raw',action='store_true'); A('--noise',type=float,default=0.,help='adaptive threshold, 0 = as the set has it'); a=ap.parse_args()
J=json.load(open(a.path)); T0=time.time(); OUT=os.path.abspath(a.out); os.makedirs(OUT,exist_ok=True); SET=os.path.abspath(os.path.join(a.sets,J['set'])); log=open(OUT+'/render.log','a')
def say(*x): s=' '.join(str(v) for v in x); print('[keys]',s,flush=True); log.write(time.strftime('%H:%M:%S ')+s+'\n'); log.flush()
PT=[dict({'pos':[0,0,0]},**p) for p in J['points']]; n=len(PT); PT=PT if n>1 else PT*2; n=len(PT); [p.setdefault('s',i/(n-1)) for i,p in enumerate(PT)]; LOOK=any('look' in p for p in PT); OVER=J.get('over',1.03)
def track(name,d,s):
    """value of one quantity at path position s: straight between two points, a smooth curve through more"""
    import numpy as np; v=np.array([np.atleast_1d(p.get(name) if p.get(name) is not None else d) for p in PT],float); x=np.array([p['s'] for p in PT])
    if n==2: w=(s-x[0])/(x[1]-x[0]); return v[0]+(v[1]-v[0])*w
    from scipy.interpolate import PchipInterpolator,CubicSpline; return CubicSpline(x,v,bc_type='natural')(s) if J.get('smooth',True) else PchipInterpolator(x,v)(s)
def count():
    """number of keys: given, or enough that the sun moves less than its own width and the camera less than `step` metres between two"""
    import numpy as np; k=J.get('keys','auto')
    if k!='auto': return int(k)
    S=np.linspace(0,1,201); P=np.array([track('pos',[0,0,0],s) for s in S]); su=np.array([track('sun',[0,0],s) for s in S]); cam=np.abs(np.diff(P,axis=0)); d=max(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()/J.get('step',.10),np.linalg.norm(np.diff(su,axis=0),axis=1).sum()/J.get('sun_step',.5)); return max(3,int(math.ceil(d))+1)
K=count(); jobs=[('k%02d'%i,i/(K-1)) for i in range(K)]
if a.only: pick=set(); [pick.update(range(int(q.split('-')[0]),int(q.split('-')[-1])+1)) for q in a.only.split(',')]; jobs=[j for i,j in enumerate(jobs) if i in pick]
jobs+=[('t%04d'%round(float(s)*1e4),float(s)) for s in a.at.split(',') if s]
f=lambda nm,e:os.path.join(OUT,nm+e); ready=lambda nm:os.path.exists(f(nm,'.png')) and (os.path.exists(f(nm,'.exr')) or nm[0]=='t')
todo=[j for j in jobs if not ready(j[0])]; say(f'{K} keys, {len(jobs)} pictures asked, {len(todo)} to do, {a.w}x{a.h}, {a.spp} samples, {a.dev}')
if not jobs or (not todo and os.path.exists(OUT+'/keys.json')): sys.exit(0)
# ---------------- the set's own arguments; its script is read, cut into statements and run here
import bpy,numpy as np
from mathutils import Vector,Matrix
os.environ.setdefault('CY','adaptive_threshold=.04,adaptive_min_samples=12' if J['set']=='palace' and not a.noise else ''); os.chdir(SET); sys.path.insert(0,SET); FIRST=(todo or jobs)[0][0]
sys.argv=[SET+'/scene.py',f(FIRST,'.png')]+[str(x) for x in J.get('args',[])]+['--w',str(a.w),'--h',str(a.h),'--spp',str(a.spp),'--exr','--dev',a.dev,'--threads',str(a.threads)]
class Stop(Exception): pass
class RK:
    base=None; call=0; cur=None; t=[]; phase=''
    def scene(s): return bpy.context.scene
    def setup(s):
        """first render call of the run: take over camera, sun, sampling"""
        sc=s.scene(); cam=sc.camera; bpy.context.view_layer.update(); M=cam.matrix_world.copy(); sun=[]
        for o in bpy.data.objects:
            if o.type=='LIGHT' and o.data.type=='SUN' and not o.name.startswith('moon'): d=o.matrix_world.to_3x3()@Vector((0,0,1)); d.normalize(); sun.append((o,math.degrees(math.atan2(d.x,d.y)),math.degrees(math.asin(max(-1,min(1,d.z))))))
        sky=[]
        if sc.world and sc.world.node_tree: sky=[(x,x.sun_rotation,x.sun_elevation) for x in sc.world.node_tree.nodes if x.type=='TEX_SKY']
        foc=cam.data.dof.focus_distance if cam.data.dof.use_dof else 5.; s.base=dict(M=M,lens=cam.data.lens,sun=sun,sky=sky,dist=J.get('look_dist',foc)); fs=J.get('fstop',0)
        if fs: cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=fs
        else: cam.data.dof.use_dof=False                                    # sharp keys: the engine's own rack focus blurs afterwards
        sc.render.use_persistent_data=os.environ.get('RK_PERSIST','1')=='1'; vl=sc.view_layers[0]; vl.use_pass_z=vl.use_pass_diffuse_color=True
        if a.noise: sc.cycles.adaptive_threshold=a.noise
        if 'sun' in {k for p in PT for k in p} and not sun: say('WARNING this set has no sun lamp here, "sun" does nothing')
        M3=M.to_3x3(); b=-M3.col[2]; h=Vector((b.x,b.y,0)).normalized() if abs(b.z)<.98 else Vector((M3.col[1].x,M3.col[1].y,0)).normalized(); s.ax=Matrix((h.cross(Vector((0,0,1))),Vector((0,0,1)),h)).transposed()       # right, up, forward, level
        t=[]; [t.append(s.pose(q/240)) for q in range(241)]; sen=cam.data.sensor_width; asp=a.h/a.w
        meta=dict(w=a.w,h=a.h,keys=[dict(s=i/(K-1),image='k%02d.png'%i,depth='k%02d.exr'%i,**s.pose(i/(K-1))) for i in range(K)],path=dict(s=[q/240 for q in range(241)],pos=[p['pos'] for p in t],rot=[p['rot'] for p in t],f=[p['f'] for p in t]),over=OVER,sensor=sen,shift=[cam.data.shift_x,cam.data.shift_y],seconds=J.get('seconds'),ease=J.get('ease','soft'),set=J['set'],args=J.get('args',[]),points=PT,spp=a.spp,sun_base=[[round(z,2) for z in x[1:]] for x in sun])
        meta['air']=bool(s.air()); json.dump(meta,open(OUT+'/keys.json.tmp','w')); os.replace(OUT+'/keys.json.tmp',OUT+'/keys.json'); d=[(Vector(t[q+1]['pos'])-Vector(t[q]['pos'])).length for q in range(240)]; say(f'scene ready after {time.time()-T0:.0f}s; camera travels {sum(d):.2f} m, {sum(d)/(K-1)*100:.1f} cm between keys')
    def air(s): return any(o.name.startswith('fog') for o in bpy.data.objects) and J['set']=='palace'
    def pose(s,x):
        """camera at path position x: position, 3x3 rotation (columns right, up, back), focal length in sensor widths"""
        B=s.base; p=B['M'].translation+s.ax@Vector(track('pos',[0,0,0],x)); R=B['M'].to_3x3()
        if LOOK: tg=B['M'].translation-R.col[2]*B['dist']+s.ax@Vector(track('look',[0,0,0],x)); R=(tg-p).to_track_quat('-Z','Y').to_matrix()
        r=track('rot',[0,0,0],x)
        if np.abs(r).max()>0: R=Matrix.Rotation(-math.radians(r[0]),3,'Z')@R@Matrix.Rotation(math.radians(r[1]),3,'X')@Matrix.Rotation(-math.radians(r[2]),3,'Z')
        return dict(pos=list(p),rot=[list(v) for v in R],f=float(track('focal',B['lens'],x)[0])/s.scene().camera.data.sensor_width)
    def place(s,x):
        c=s.scene().camera; p=s.pose(x); c.matrix_world=Matrix.Translation(p['pos'])@Matrix(p['rot']).to_4x4(); c.data.lens=p['f']*c.data.sensor_width/OVER; da,de=track('sun',[0,0],x)
        for o,az,el in s.base['sun']: q,e=math.radians(az+da),math.radians(el+de); o.rotation_euler=Vector((math.sin(q)*math.cos(e),math.cos(q)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler()
        for nd,r0,e0 in s.base['sky']: nd.sun_rotation=r0+math.radians(da); nd.sun_elevation=e0+math.radians(de)
        bpy.context.view_layer.update()
    def raw(s,nm,c,e): return f(nm,f'.raw{c}{e}')
    def centred(s,nm):
        """depth of the exact pixel centres (the ordinary pass is one jittered sample): one sample, no light"""
        sc=s.scene(); c=sc.cycles; r=sc.render; im=r.image_settings; keep=[(c,k,getattr(c,k)) for k in('samples','use_denoising','max_bounces','pixel_filter_type','filter_width','use_adaptive_sampling')]; fp=r.filepath
        c.samples=1; c.use_denoising=False; c.max_bounces=0; c.pixel_filter_type='BOX'; c.filter_width=.01; c.use_adaptive_sampling=False; ORIG()
        m=s.fmt(); im.media_type='MULTI_LAYER_IMAGE'; im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='32'; im.exr_codec='ZIP'; bpy.data.images['Render Result'].save_render(s.raw(nm,'z','.exr'),scene=sc); s.back(m); [setattr(*k) for k in keep]; r.filepath=fp
    KS=('media_type','file_format','color_mode','color_depth','exr_codec')
    def fmt(s): im=s.scene().render.image_settings; return [getattr(im,k,None) for k in s.KS]
    def back(s,m):
        im=s.scene().render.image_settings
        for k,v in zip(s.KS,m):
            try: setattr(im,k,v)
            except Exception: pass
    def render(s,write_still=False,**kw):
        """stands in for bpy.ops.render.render inside the set's script"""
        sc=s.scene(); r=sc.render; im=r.image_settings; c=s.call; s.call+=1
        if s.base is None: s.setup()
        if s.phase!='replay':
            L=[(nm,x) for nm,x in todo if not os.path.exists(s.raw(nm,c,'.exr'))]; m=s.fmt(); fp=r.filepath
            for i,(nm,x) in enumerate(L):
                if a.time and time.time()-T0>a.time-1.3*(np.mean(s.t[-4:]) if s.t else 0): say('time is up, start again to go on'); raise Stop
                t1=time.time(); s.place(x); sc.cycles.seed=1+int(round(x*9973))
                if c==0: s.centred(nm)
                r.filepath=OUT+'/_tmp'; ORIG(); rr=bpy.data.images['Render Result']
                if c==0: im.media_type='MULTI_LAYER_IMAGE'; im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'; rr.save_render(s.raw(nm,c,'m.exr'),scene=sc)
                im.media_type='IMAGE'; im.file_format='OPEN_EXR'; im.color_mode='RGB'; im.color_depth='32'; im.exr_codec='ZIP'; t_=s.raw(nm,c,'.part.exr'); rr.save_render(t_,scene=sc); os.replace(t_,s.raw(nm,c,'.exr')); s.back(m); dt=time.time()-t1; s.t.append(dt); say(f"{nm} s={x:.4f} {['picture','air'][min(c,1)]} {dt:.1f}s ({i+1}/{len(L)})")
            r.filepath=fp
        s.place(s.cur[1])
        if write_still: p=r.filepath; multi=getattr(im,'media_type','')=='MULTI_LAYER_IMAGE'; shutil.copy(s.raw(s.cur[0],c,'m.exr' if multi else '.exr'),p if p.endswith('.exr') else p+'.exr')
    def save_render(s,path,scene=None,**k): c=max(s.call-1,0); shutil.copy(s.raw(s.cur[0],0 if getattr(s.scene().render.image_settings,'media_type','')=='MULTI_LAYER_IMAGE' else c,'m.exr' if getattr(s.scene().render.image_settings,'media_type','')=='MULTI_LAYER_IMAGE' else '.exr'),path)
rk=RK(); ORIG=bpy.ops.render.render; fix=lambda t:t.replace('bpy.ops.render.render(','__RK.render(').replace("bpy.data.images['Render Result']",'__RK').replace('r.use_persistent_data = False','r.use_persistent_data = True').replace('S.render.use_persistent_data=False','S.render.use_persistent_data=True')
def slim(nm):
    """keep only what the engine reads: exact depth, light (picture / paint), paint brightness"""
    try: import OpenEXR
    except ImportError: shutil.copy(rk.raw(nm,0,'m.exr'),f(nm,'.exr')); return
    def layers(p):
        r={}
        with OpenEXR.File(p) as e:
            for q in e.parts:
                for n_,c in q.channels.items(): r[(q.name()+'.'+n_ if len(e.parts)>1 else n_).lower()]=np.asarray(c.pixels)
        return r
    def rgb(E,*w):
        for k in sorted(E):
            if any(x in k for x in w) and 'denois' not in k and 'noisy' not in k:
                if E[k].ndim==3: return E[k][...,:3].astype(np.float32)
                if k.endswith('.r'): return np.stack([E[k[:-1]+x] for x in 'rgb'],-1).astype(np.float32)
    E=layers(rk.raw(nm,0,'m.exr')); Z=layers(rk.raw(nm,'z','.exr')); z=next(v for k,v in Z.items() if 'depth' in k and 'denois' not in k); z=(z if z.ndim==2 else z[...,0]).astype(np.float32); C,D=rgb(E,'combined'),rgb(E,'diffcol','diffuse color'); ch={'Depth.Z':z.copy()}
    for nm_,q in(('Combined',C),('DiffCol',D)):
        if q is not None: ch.update({f'{nm_}.{x}':q[...,i].astype(np.float16).copy() for i,x in enumerate('RGB')})
    t=f(nm,'.part.exr'); OpenEXR.File({'compression':OpenEXR.DWAA_COMPRESSION,'type':OpenEXR.scanlineimage},ch).write(t); os.replace(t,f(nm,'.exr'))
def lite(p):
    """haze is soft: half precision, light compression (a tenth of the size)"""
    try: import OpenEXR
    except ImportError: return
    if os.path.exists(p):
        with OpenEXR.File(p) as e: c=next(iter(e.parts[0].channels.values())).pixels[...,:3].astype(np.float16)
        OpenEXR.File({'compression':OpenEXR.DWAA_COMPRESSION,'type':OpenEXR.scanlineimage},{x:c[...,i].copy() for i,x in enumerate('RGB')}).write(p+'.part'); os.replace(p+'.part',p)
def done(nm):
    if nm[0]!='t': slim(nm); lite(f(nm,'_air.exr'))
    elif not a.raw:
        for e in('.exr','_air.exr','_layers.exr'): os.path.exists(f(nm,e)) and os.remove(f(nm,e))
    if os.path.exists(f(nm,'_layers.exr')): os.remove(f(nm,'_layers.exr'))
    if not a.raw: [os.remove(p) for p in glob.glob(f(nm,'.raw*'))]
def body(p): return ast.parse(fix(open(os.path.join(SET,p)).read()),p).body
rk.cur=(todo or jobs)[0]; G={'__name__':'__main__','__file__':SET+'/scene.py','__RK':rk,'__builtins__':builtins}; run=lambda q:exec(compile(ast.Module([q],[]),'scene.py','exec'),G)
try:
    if J['set']=='skysea':                                       # its render and finish are one function called per picture
        src=fix(open(SET+'/scene.py').read()).replace('return shot(O.frame,O.out)','return __RK.each(shot,O)'); assert '__RK.each' in src
        def each(shot,O):
            for j in todo: rk.cur=j; rk.call=0; globals()['ONE']=j; shot(O.frame,f(j[0],'.png')); done(j[0])
        rk.each=each; _r=rk.render; rk.render=lambda *q,**k:(globals().__setitem__('todo_',0),_one(*q,**k))[1]
        def _one(*q,**k):
            global todo; keep=todo; todo=[rk.cur]
            try: return _r(*q,**k)
            finally: todo=keep
        exec(compile(src,SET+'/scene.py','exec'),G)
    else:
        S_=body('scene.py'); cut=next((i for i,q in enumerate(S_) if isinstance(q,ast.Assign) and getattr(q.targets[0],'id','')=='SHOOT'),None)
        if cut is not None: S_=S_[:cut]+body('shoot.py')              # akrotiri keeps light, camera and render in shoot.py
        first=None
        for i,q in enumerate(S_):
            c0=rk.call; run(q)
            if first is None and rk.call>c0: first=i
        done(todo[0][0]); rk.phase='replay'; say(todo[0][0],'finished')
        for j in todo[1:]:                                       # the pictures are rendered; only the set's own finishing runs again, per picture
            rk.cur=j; rk.call=0; o=f(j[0],'.png'); G['a'].out=o; G.update(out=o,stem=os.path.splitext(o)[0])
            for q in S_[first:]: run(q)
            done(j[0]); say(j[0],'finished')
except Stop: sys.exit(3)
[os.remove(p) for p in glob.glob(OUT+'/_tmp*')+glob.glob(OUT+'/*_layers.exr')+glob.glob(OUT+'/*_lin.exr')]; say(f'all done, {time.time()-T0:.0f}s, {np.mean(rk.t) if rk.t else 0:.1f}s per render call')

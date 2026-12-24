"""Light, sky, camera, render, finish. Run by scene.py in its own namespace, once per picture (see --batch)."""
el,az,sc,sw,sk,hz,hk,hD,look,evo,evi=L
SK=VIEW if VIEW in tune.SUN else a.cam
if SK in tune.SUN and a.light in tune.SUN[SK]: el,az,sw=tune.SUN[SK][a.light]
b=M.NB('sky',True); tc=b.n('TexCoord',out=0); up=b.sep(tc,2)
if a.light=='night':          # clear June night: indigo, a paler band low over the sea, stars
    st=b.t.nodes.new('ShaderNodeTexVoronoi'); b.set(st.inputs['Vector'],tc); st.inputs['Scale'].default_value=95.; sr=b.mul(b.ss(st.outputs['Distance'],.055,.0),b.ss(b.sep(st.outputs['Color'],0),.72,1.,0.,1.)); sr=b.mul(sr,b.ss(up,.03,.2)); g1=b.mix(b.ss(up,-.02,.45),(.040,.080,.175,1.),(.010,.024,.070,1.)); plain=b.n('Background',Color=g1,Strength=sk); bg=b.n('Background',Color=b.mix(sr,g1,(1.6,1.7,1.9,1.)),Strength=sk)
elif a.light=='ashdark':
    n=b.noise(b.vec('MULTIPLY',tc,(1.,1.,2.6)),2.2,6.,.6); H=tuple(x*hk for x in hz); c=b.mix(b.ss(up,.03,.5),H+(1.,),tuple(x*.6 for x in H)+(1.,)); c1=b.mix(b.mul(b.mul(b.ss(n,.35,.7),.35),b.ss(up,.03,.2)),c,tuple(x*.62 for x in H)+(1.,)); plain=b.n('Background',Color=(.35,.335,.295,1.),Strength=sk); bg=b.n('Background',Color=c1,Strength=1.)
else:
    sky=b.n('TexSky',props={'sky_type':'MULTIPLE_SCATTERING','sun_disc':False,'sun_elevation':rad(el),'sun_rotation':rad(az),'aerosol_density':1.3 if a.light!='golden' else 1.8}); pr=b.vec('DIVIDE',tc,b.n('CombineXYZ',i0=b.add(b.math('MAXIMUM',up,.0),.12),i1=b.add(b.math('MAXIMUM',up,.0),.12),i2=1.)); n=b.noise(b.vec('MULTIPLY',pr,(.55,1.5,1.)),.9,8.,.62,.6)
    cl=b.mul(b.ss(n,.50,.78),b.ss(up,.015,.12)); wb=tune.CLOUD[a.light]; sky=b.mix(.78,sky,(9.5,9.6,9.6,1.)) if PUM and a.light=='morning' else sky; sm=b.mix(cl,b.mix(1.,sky,(b.mix(b.ss(up,.0,.32),tune.SKYLOW[a.light]+(1.,),tune.SKYHIGH[a.light]+(1.,)) if a.light in tune.SKYLOW else tune.SKYTINT[a.light]+(1.,)),'MULTIPLY'),wb+(1.,)); bg=b.n('Background',Color=sm,Strength=sk); plain=b.n('Background',Color=sky,Strength=sk*1.06)
bg=b.n('MixShader',i0=b.n('LightPath'),i1=plain,i2=bg); o=b.t.nodes.new('ShaderNodeOutputWorld'); b.t.links.new(bg,o.inputs[0]); S.world=b.m
if sw>0 and not PACK:
    pale=PUM and a.light=='morning'; l=bpy.data.lights.new('sun','SUN'); l.energy=sw*(.34 if pale else 1.); l.color=sc; l.angle=rad(9. if pale else .6 if el>8 else 1.4); so=bpy.data.objects.new('sun',l); S.collection.objects.link(so)
    from mathutils import Vector; d=Vector((math.sin(rad(az))*math.cos(rad(el)),math.cos(rad(az))*math.cos(rad(el)),math.sin(rad(el)))); so.rotation_euler=d.to_track_quat('Z','Y').to_euler()
M.set_haze(hz+(1.,),hk,hD) if not(PUM and a.light=='morning') else M.set_haze((.60,.60,.585,1.),1.,260)
if INSIDE and not SMALL:
    l=bpy.data.lights.new('portal','AREA'); l.shape='RECTANGLE'; l.size=2.0; l.size_y=1.35; l.cycles.is_portal=True; po=bpy.data.objects.new('portal',l); po.location=(0,-.05,4.275); po.rotation_euler=(rad(90),0,0); S.collection.objects.link(po)
    f=tune.FILL[a.light] if a.cam!='room' and not PACK else tune.PACKFILL if PACK else None
    if PACK: po.data.cycles.is_portal=False; po.hide_render=True
    if f: l=bpy.data.lights.new('fill','AREA'); l.shape='RECTANGLE'; l.size=1.0; l.size_y=1.9; l.energy=f[0]; l.color=f[1]; fo=bpy.data.objects.new('fill',l); fo.location=(-2.5,2.1,4.35); fo.rotation_euler=Vector((-2.5-.1,2.1-.55,4.35-4.0)).to_track_quat('Z','Y').to_euler(); fo.visible_camera=False; S.collection.objects.link(fo)
    if a.cam=='room': l=bpy.data.lights.new('skyfill','AREA'); l.shape='RECTANGLE'; l.size=1.9; l.size_y=1.25; l.energy=tune.ROOMSKY.get(a.light,30.); l.color=(.86,.93,1.); fo=bpy.data.objects.new('skyfill',l); fo.location=(0,-.02,4.28); fo.rotation_euler=Vector((0,-1,.16)).to_track_quat('Z','Y').to_euler(); fo.visible_camera=False; S.collection.objects.link(fo)
    if a.lamp=='on' or (a.lamp=='auto' and a.light=='night'):          # the oil lamp
        bw,oil,tip=g3.oillamp(); lx,ly,lz,lr=-.36,.40,3.616,2.5; m_=lambda V:g.rotz(V*1.12,lr)+[lx,ly,lz]; g.mesh('lampbowl',m_(bw[0]),bw[1],bw[2],pot); bo=M.NB('oil'); g.mesh('lampoil',m_(oil[0]),oil[1],{},bo.out(bo.bsdf('#4a3410',.08,None,.5)))
        t_=m_(np.array([tip]))[0]; wk=g2.log((t_[0]+.012,t_[1]+.006,t_[2]-.006),(t_[0],t_[1],t_[2]+.007),.0042,9,0.,.2,4,1.,0); g.mesh('wick',*wk,M.dark())
        z_=np.linspace(0,1,40); fr=.0068*np.sin(np.pi*np.clip(z_,0,1)**.62)**.85*(1-z_)**.35+.0002; V,F,At=g.lathe(np.c_[fr,z_*.050],28,.03,3,60); u_=V[:,2]/.050; V=V+np.c_[.0045*np.sin(u_*3.4)*u_+.004*u_**2,.002*np.sin(u_*5.),V[:,0]*0]; fb_=M.NB('flame'); lh=fb_.att('v'); em=fb_.n('Emission',Color=fb_.mix(fb_.ss(lh,.0,.28),(.10,.22,1.,1.),fb_.mix(fb_.ss(lh,.45,1.),(1.,.50,.12,1.),(1.,.26,.03,1.))),Strength=fb_.mul(fb_.ss(lh,.02,.42,.35,tune.FLAME),fb_.ss(lh,1.,.62,.30,1.))); em=fb_.n('MixShader',i0=fb_.math('MULTIPLY',fb_.ss(fb_.n('LayerWeight',out=1,Blend=.5),.93,.30),fb_.ss(lh,.0,.22,.35,1.)),i1=fb_.n('BsdfTransparent'),i2=em); o_=fb_.t.nodes.new('ShaderNodeOutputMaterial'); fb_.t.links.new(em,o_.inputs[0]); fo=g.mesh('flame',V+t_+[0,0,.004],F,At,fb_.m); fo.visible_shadow=False; fo.visible_diffuse=False
        l=bpy.data.lights.new('lamp','POINT'); l.energy=tune.LAMPW; l.color=(1.,.50,.17); l.shadow_soft_size=.012; fo=bpy.data.objects.new('lamp',l); fo.location=t_+[0,0,.022]; S.collection.objects.link(fo)
# ------------------------------------------------------------------ cameras
    if (a.light=='golden' or PACK) and a.cam!='room':                 # last sun through the west rooms' windows and the inner door: rakes the window wall, the jug and the sill
        l=bpy.data.lights.new('shaft','AREA'); l.shape='RECTANGLE'; SH=tune.SHAFT['packed' if PACK else a.cam]; l.size,l.size_y,l.energy,l.spread=SH[:4]; l.color=(1.,.60,.30) if not PACK else (1.,.86,.68); fo=bpy.data.objects.new('shaft',l); fo.location=SH[4]; fo.rotation_euler=(Vector(SH[4])-Vector(SH[5])).to_track_quat('Z','Y').to_euler(); fo.visible_camera=False; S.collection.objects.link(fo)
        if PACK:                                                      # light finds its way through a ragged gap: a torn screen between the lamp and the ash
            A_,B_=Vector(SH[4]),Vector(SH[5]); d_=(B_-A_).normalized(); e1=d_.cross(Vector((0,0,1))).normalized(); e2=e1.cross(d_); C_=A_+(B_-A_)*.52; u_=np.linspace(-1.3,1.3,261); U_,W_=np.meshgrid(u_,u_,indexing='ij'); uu,ww=U_.ravel(),W_.ravel(); qg=np.c_[uu,ww*0,ww]; ce=.05*g.fbm(qg*[0,0,1],1.5,3,5)+.030*g.fbm(qg*[0,0,1],7.,3,6)+.08*ww; wd_=np.clip(.030+.040*g.fbm(qg*[0,0,1],2.6,3,7)+.018*g.fbm(qg*[0,0,1],11.,3,8),0,1)*np.clip(1.15-(np.abs(ww+.05)/.62)**3,0,1); hole=(np.abs(uu-ce)<wd_)|(g.fbm(qg,9.,3,9)>.46)&(np.abs(uu-ce)<.22)&(np.abs(ww)<.6)
            F_=g.grid_faces(261,261); F_=F_[~hole[F_].any(1)]; V_=np.array(C_)+uu[:,None]*np.array(e1)+ww[:,None]*np.array(e2); sc_=g.mesh('gap',V_,F_,{},M.dark(),smooth=False); sc_.visible_camera=False
CAMS=tune.CAMS
p,t,lens,fs,foc,sh=CAMS[VIEW]; c=bpy.data.cameras.new('cam'); c.lens=lens; c.sensor_width=36; c.shift_y=sh; c.clip_start=.02; c.clip_end=2e5; co=bpy.data.objects.new('cam',c); co.location=p; q=(Vector(t)-Vector(p)); co.rotation_euler=q.to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(co); S.camera=co
if PUM and a.cam in('square','street'): co.location.z+=.45
c.dof.use_dof=True; c.dof.aperture_fstop=fs; c.dof.focus_distance=abs((Vector(foc)-Vector(p)).dot(q.normalized())); c.dof.aperture_blades=7
# ------------------------------------------------------------------ render
if os.environ.get('AK_NOSC'):
    for o in list(bpy.data.objects):
        if o.modifiers: bpy.data.objects.remove(o)
S.render.engine='CYCLES'; C=S.cycles
if a.dev!='CPU':
    pf=bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type=a.dev; pf.get_devices()
    for d in pf.devices: d.use=d.type==a.dev
    C.device='GPU'
S.render.threads_mode='FIXED'; S.render.threads=a.threads; C.samples=a.spp; C.use_adaptive_sampling=True; C.adaptive_threshold=.04; C.use_light_tree=False; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_input_passes='RGB_ALBEDO_NORMAL'; C.denoising_prefilter='ACCURATE'
C.max_bounces=6 if INSIDE else 4; C.diffuse_bounces=C.max_bounces-1; C.glossy_bounces=2; C.transmission_bounces=2; C.transparent_max_bounces=4; C.sample_clamp_indirect=6; C.caustics_reflective=False; C.caustics_refractive=False; C.blur_glossy=1.
try: C.debug_use_compact_bvh=True
except Exception as e: print('nocompact',e)
if os.environ.get('AK_TL'): C.texture_limit_render=os.environ['AK_TL']
S.render.resolution_x=a.w; S.render.resolution_y=a.h; S.render.resolution_percentage=100; S.render.use_persistent_data=False; S.frame_set(1)
if a.crop: v=[float(x) for x in a.crop.split(',')]; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=v
S.view_settings.view_transform='AgX'; S.view_settings.look=look; S.view_settings.exposure=(evi if INSIDE else evo)+a.ev+tune.CAMEV.get(VIEW,tune.CAMEV.get(a.cam,0.))+tune.LEV.get((VIEW,a.light),0.); S.display_settings.display_device='sRGB'
vl=S.view_layers[0]
if a.exr: vl.use_pass_z=vl.use_pass_normal=vl.use_pass_diffuse_color=vl.use_pass_mist=True; S.world.mist_settings.start=0; S.world.mist_settings.depth=120; vl.cycles.denoising_store_passes=a.dn<1; vl.update_render_passes()
vl.cycles.denoising_store_passes=a.dn<1; vl.update_render_passes()
A_STOP=os.environ.get('AK_STOP')
if a.blend: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
nv=sum(len(m.vertices) for m in bpy.data.meshes); 
import collections; cn=collections.Counter()
for m in bpy.data.meshes: cn[m.name.split('.')[0]]+=len(m.vertices)
print(cn.most_common(28)); print(f'BUILD {time.time()-T0:.0f}s verts {nv/1e6:.2f}M',flush=True); t1=time.time()
if a.crop=='' and os.environ.get('AK_PICK'):
    dg=bpy.context.evaluated_depsgraph_get(); fr=[co.matrix_world@v for v in c.view_frame(scene=S)]; bpy.context.view_layer.update(); fr=[co.matrix_world@v for v in c.view_frame(scene=S)]
    for uv in os.environ['AK_PICK'].split(';'):
        u,v=[float(k) for k in uv.split(',')]; pt=fr[3].lerp(fr[0],u).lerp(fr[2].lerp(fr[1],u),v); o_=co.matrix_world.translation; h=S.ray_cast(dg,o_,(pt-o_).normalized()); print('PICK',uv,h[4].name if h[4] else None,h[1][:] if h[0] else 0)
if os.environ.get('AK_STOP'): sys.exit()
base=os.path.splitext(os.path.abspath(a.out))[0]; S.render.filepath=base+'_tmp'; I=S.render.image_settings
if os.environ.get('AK_LOG'): bpy.app.handlers.render_stats.append(lambda t:print('ST',round(time.time()-t1),t,flush=True))
lay=base+'_layers.exr'
if a.exr or a.dn<1: I.media_type='MULTI_LAYER_IMAGE'; I.file_format='OPEN_EXR_MULTILAYER'; I.color_depth='16'; I.exr_codec='DWAA' if a.exr else 'ZIP'; S.render.filepath=lay; bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render()
rr=bpy.data.images['Render Result']
try: I.media_type='IMAGE'
except Exception: pass
I.file_format='OPEN_EXR'; I.color_depth='32'; I.exr_codec='ZIP'; tmp=base+'_lin.exr'; rr.save_render(tmp); print(f'RENDER {time.time()-t1:.0f}s',flush=True)
import post; raw=None
if a.dn<1:                                                # a share of the render before denoising (pip install OpenEXR; without it the picture is simply fully denoised)
    try:
        import OpenEXR; ch={k:v for p_ in OpenEXR.File(lay,separate_channels=True).parts for k,v in p_.channels.items()}; k=next(k[:-1] for k in ch if 'Noisy Image' in k and k.endswith('R')); raw=np.stack([ch[k+x].pixels for x in 'RGB'],-1).astype(np.float32)[::-1].copy()
    except Exception as e: print('raw skipped',repr(e),list(ch)[:40] if 'ch' in dir() else '')
post.finish(tmp,a.out,S,raw=raw,dn=a.dn,sharp=a.sharp,sat=tune.SAT.get((a.light,a.state),1.),bloom=tune.BLOOM.get(a.light,.06),grain=a.grain,vig=.16 if not a.crop else 0.); os.path.exists('keeplin') or os.remove(tmp)
if not a.exr and os.path.exists(lay): os.remove(lay)
import resource; print(f'DONE {time.time()-T0:.0f}s peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6:.1f}GB')

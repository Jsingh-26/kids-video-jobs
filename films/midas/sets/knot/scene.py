"""python scene.py OUT.png CAMERA W H SPP [pull=0..1.3] [cut=0..1] [slack=0..1] [ang=0..360 (orbit)] [exr=1] [dev=CPU|OPTIX] [seed=0] [threads=2] [time=sec] [fast=1] [crop=x0/y0/x1/y1] [ev=0]
CAMERA: knot peg cart yoke road | loose pole wheel macro orbit | top cutlow pegfloor ruts
[sky=day|night|flash (hall cameras)] [oldcut=1 (the cut of pass 2)]"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
T0=time.time(); from util import *; import knotsim,rope,mats,cart,places,post
OUT,CAM,W,H,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); O=dict(a.split('=') for a in sys.argv[6:]); g=lambda k,d:type(d)(O.get(k,d))
PULL,CUT,FAST=g('pull',0.),g('cut',0.),g('fast',0); KC=Vector(cart.KC); close=CAM in('knot','peg','macro','orbit','top'); SKY=O.get('sky','day'); NEWCUT=CUT>0 and 'oldcut' not in O; MODE={'loose':'loose','pole':'bare','pegfloor':'bare'}.get(CAM,'tied'); ROAD=CAM in('road','wheel','ruts'); SLACK=g('slack',1.) if MODE!='tied' else 0.
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
# lens, position, target, focus point, f-stop, exposure
from finish import CAMS
lens,loc,tgt,foc,fst,ev=CAMS[CAM]
if CAM=='orbit': import finish; loc,tgt,foc=finish.orbit(float(O.get('ang',0)))
if CAM in('knot','peg'): lens*=(1-.33*min(1.3,PULL))*(1-.24*min(1,CUT*2)); tgt=(tgt[0],tgt[1],tgt[2]+.09*PULL-.05*CUT)      # keep the head of the peg in frame as it comes out
M=dict(old=mats.wood('old',(.27,.165,.090),.55,.7,.62),pole=mats.wood('pole',(.200,.118,.068),.50,1.,.55),yoke=mats.wood('yoke',(.215,.122,.066),.42,1.,.55),wheel=mats.wood('wheel',(.250,.155,.088),.62,.4,.55),peg=mats.wood('peg',(.30,.180,.095),.25,.8,.35,.8),pin=mats.pegwood(),beam=mats.wood('beam',(.155,.090,.050),.18,.2,.4))
cart.build(M,PULL,not ROAD,MODE)
if NEWCUT: import slash; C,cl,rad,ENDN,nh=slash.get(int(O.get('knot',3)),CUT,CAM in('cutlow','top','cart','orbit','yoke'))
else: ENDN=None; C,cl,rad=knotsim.get(int(O.get('knot',3)),CUT,SLACK)
far=CAM in('cart','road','wheel','ruts')
if MODE=='bare': hp=np.array([cart.PX,0,0]); k_=[i for i,c_ in enumerate(C) if c_[:,0].max()<-.012]; C=[C[i] for i in k_]; cl=[cl[i] for i in k_]; rad=np.array([rad[i] for i in k_]); print('cords left on the pole',len(C))
if CAM=='pegfloor': C,cl,rad=C[:1],cl[:1],rad[:1]; C=[C[0]+[0,0,-9.]]; import cart as c_; dz=np.array([-.62,.785,.0045]); dz/=np.linalg.norm(dz); s_=np.cross(dz,[0,0,1.]); s_/=np.linalg.norm(s_); c_.pegmesh(M,(2.62,.10,.0225),np.stack([s_,np.cross(dz,s_),dz],1))
hs=CAM in('knot','peg','macro','orbit','top','cutlow'); fine=not FAST and not far
key=os.path.join(__import__('tempfile').gettempdir(),'grope_%s_%.3f_%s_%s%d%d%d.pkl'%(O.get('knot',3),CUT,MODE+str(SLACK),'c' if hs else '',fine,FAST,int(os.path.getmtime(rope.__file__)+os.path.getmtime(knotsim.__file__)+(os.path.getmtime(slash.__file__)+7*nh+len(C) if NEWCUT else 0))))
import pickle
if os.path.exists(key): r=pickle.load(open(key,'rb'))
else: r=rope.ropes(C,cl,rad,ds=.0021 if fine else .0034,seg=20 if fine else 10,cutn=knotsim.CUTN if CUT>0 else None,endn=ENDN,hairs=(150000 if hs else int(60000*min(1,len(C)/20)) if MODE=='bare' else 60000) if not FAST and not far else 14000,strips=9000 if fine else 1200)
# cords buried deep inside the knot can never be seen: drop them (saves about a third of the memory)
if 'culled' not in r and CUT==0 and MODE=='tied':
    v=r['V']; l=np.linalg.norm(v,axis=1); u=v/l[:,None]; from scipy.spatial import cKDTree; n=6000; i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; B=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]; tr=cKDTree(B); b=tr.query(u)[1]; env=np.zeros(n); np.maximum.at(env,b,l); env=env[tr.query(B,k=9)[1]].min(1); keep=l>env[b]-.040; print('rope kept %.2f'%keep.mean()); f=r['F'][keep[r['F']].any(1)]; used=np.zeros(len(v),bool); used[f]=1; m_=np.cumsum(used)-1; r['F']=m_[f]
    for k in('V','uv','groove','contact','cid','endc'): r[k]=r[k][used]
    r['culled']=1
if not os.path.exists(key): pickle.dump(r,open(key,'wb'))
m=mats.bark(); mh=mats.bark('hair',True); K=cart.KC
obj('rope',r['V']+K,r['F'],m,uv=r['uv'],attrs={k:r[k] for k in('groove','contact','cid','endc')}); hair('h1',r['hair1'][0]+K,.00010,mh,r['hair1'][1]); hair('h2',r['hair2'][0]+K,.00012,mh,r['hair2'][1]); a=r['strip']; obj('strips',a[0]+K,a[1],m,uv=a[3],attrs={'cid':a[2],'groove':np.ones(len(a[0])),'contact':np.zeros(len(a[0]))})
if 'fray' in r: hair('fray',r['fray'][0]+K,.00013,mh,r['fray'][1])
del r
def light(kind,loc,to,e,col,size=.5,sy=None,spread=None,**k):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=col
    if kind=='AREA': l.shape='RECTANGLE' if sy else 'DISK'; l.size=size; l.size_y=sy or size; l.spread=spread or 3.1
    elif kind=='SUN': l.angle=size
    elif kind=='SPOT': l.shadow_soft_size=size; l.spot_size=spread or .6; l.spot_blend=.6
    o=bpy.data.objects.new('l',l); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; return o
w=bpy.data.worlds.new('w'); s.world=w
if not ROAD:
    places.hall(M,CAM); N=NT(w); N.end(N.n('Background',{'Color':(.5,.6,.8),'Strength':.02}))
    door=Vector((places.DX,places.WYH,2.15)); d=(KC-Vector((places.DX,places.WYH,2.95))).normalized(); 
    if SKY!='day':                                                      # night: only the sky's blue in the doorway; flash: lightning low outside it
        FL=SKY=='flash'
        for m_ in('out','outg'):
            for n_ in bpy.data.materials[m_].node_tree.nodes:
                if n_.type=='EMISSION': NN=NT.__new__(NT); NN.m=bpy.data.materials[m_]; NN.t=bpy.data.materials[m_].node_tree; NN.out=None; l_=n_.inputs['Color'].links[0].from_socket; n_.inputs['Color'].links and NN.t.links.new(NN.mix(1.,l_,(.55,.72,1.) if FL else (.30,.48,1.),'MULTIPLY'),n_.inputs['Color']); q_=n_.inputs['Strength'].links[0].from_socket; NN.t.links.new(NN.mul(q_,.42 if FL else .045),n_.inputs['Strength'])
        if FL: light('SUN',KC-d*9,KC,34.,(.72,.84,1.),.004)
        else: light('SUN',KC-d*9,KC,2.6,(.55,.70,1.),.012)
        light('AREA',door+Vector((0,.45,0)),door+Vector((.55,-3,-.9)),150 if FL else 85,(.60,.76,1.),1.6,3.6); light('AREA',(4.6,-6.2,4.9),(1.4,0,.7),34 if FL else 26.,(.50,.64,1.),2.2); w.node_tree.nodes['Background'].inputs['Strength'].default_value=.006
    else: light('SUN',KC-d*9,KC,21. if CAM!='cart' else 24,(1.,.79,.55),.009)
    if SKY=='day': light('AREA',door+Vector((0,.45,0)),door+Vector((.55,-3,-.9)),190,(.80,.89,1.),1.6,3.6)                                        # sky through the doorway
    if SKY!='day': pass
    elif CAM=='cart': light('AREA',(4.6,-6.2,4.9),(1.4,0,.7),150,(1.,.80,.60),2.2); light('AREA',(-3.6,-5.6,2.6),(.1,-.6,.5),190,(.74,.85,1.),2.0)
    else: light('AREA',(5.6,3.0,3.3),KC,85,(1.,.84,.66),.9); light('AREA',(4.4,-3.2,2.2),KC,62 if CAM not in('yoke','pole') else 40,(.62,.76,1.),2.)
    bpy.context.view_layer.update()
    # dust hanging in the light
    rg=np.random.default_rng(5); k=1500 if CAM=='cart' and SKY=='day' else 420; t=rg.random((k,1)); c=np.array(door)+(np.array(KC)-np.array(door))*t*1.25+rg.normal(size=(k,3))*[.55,.4,.7]; e=mat('mote'); places.pebbles('motes',c,rg.uniform(.0004,.0011,k)*(1.3 if CAM=='cart' else .55),e.end(e.n('BsdfTranslucent',{'Color':(.95,.85,.7)})),rg)
else:
    if CAM=='ruts': places.HAZE=(.66,.76,.88); places.RUTX=.55
    print('grass',places.steppe(M,CAM)); NOON=CAM=='ruts'; az,el=np.radians(-74 if NOON else 38),np.radians(47. if NOON else 11.5); sd=Vector((np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el))); light('SUN',sd*50,(0,0,0),5.4 if NOON else 6.8,(1.,.90,.76) if NOON else (1.,.64,.34),.009 if NOON else .012)
    N=NT(w); D=N.n('TexCoord',out=0); x=N.sep(D); z=N.m2('MAXIMUM',x[2],0); sunv=N.n('VectorMath',{0:D,1:tuple(sd)},operation='DOT_PRODUCT',out=1); glow=N.m2('POWER',N.m2('MAXIMUM',sunv,0),7); glow2=N.m2('POWER',N.m2('MAXIMUM',sunv,0),90)
    c=N.mix(N.map(z,0,.10),(.98,.66,.38),(.80,.66,.52)) if not NOON else N.mix(N.map(z,0,.16),(.80,.86,.92),(.52,.68,.90)); c=N.mix(N.map(z,.05,.42),c,(.285,.42,.62) if not NOON else (.17,.33,.66)); c=N.mix(N.mul(glow,.55 if not NOON else .12),c,(1.15,.70,.36) if not NOON else (1.,.96,.88)); dv=N.add(z,.10); cv=N.xyz(N.m2('DIVIDE',x[0],dv),N.mul(N.m2('DIVIDE',x[1],dv),2.4),0); n=N.noise(cv,.62,8,.60,.5); n2=N.noise(cv,2.6,6,.6,.8); cl_=N.mul(N.map(N.add(n,N.mul(n2,.22)),.56,.80),N.map(z,.03,.16)); c=N.mix(N.mul(cl_,.75),c,N.mix(glow,(1.0,.80,.62),(1.6,1.10,.66)) if not NOON else (.98,.98,.98)); st=N.add(.76,N.mul(glow2,3.)); N.end(N.n('Background',{'Color':c,'Strength':st}))
    rg=np.random.default_rng(6); k=700; c=np.stack([rg.uniform(-1.6,6,k),rg.uniform(-1.8,2.6,k),rg.uniform(.05,1.6,k)**1.2],-1); c=c[np.linalg.norm(c-np.array(loc),axis=1)>2.6]; k=len(c); e=mat('mote'); places.pebbles('motes',c,rg.uniform(.0004,.0011,k),e.end(e.n('BsdfTranslucent',{'Color':(.95,.8,.6)})),rg)
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; c.lens=lens; o.location=loc; dr=Vector(tgt)-Vector(loc); o.rotation_euler=dr.to_track_quat('-Z','Y').to_euler(); c.dof.use_dof=True; c.dof.focus_distance=(Vector(foc)-Vector(loc)).dot(dr.normalized()); c.dof.aperture_fstop=fst; c.dof.aperture_blades=9; c.clip_end=20000; bpy.context.view_layer.update(); c.clip_start=.02
s.render.engine='CYCLES'; cy=s.cycles; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=float(O.get('noise',.02)); cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; print('mesh %.0f s'%(time.time()-T0)); cy.max_bounces=6; cy.diffuse_bounces=4; cy.glossy_bounces=3; cy.transmission_bounces=4; cy.volume_bounces=1; cy.sample_clamp_indirect=6; cy.seed=int(O.get('seed',0)); cy.caustics_reflective=False
if 'time' in O: cy.time_limit=float(O['time'])
dev=O.get('dev','CPU')
if dev!='CPU':
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=dev; p.get_devices()
    for q in p.devices: q.use=q.type==dev
    cy.device='GPU'
else: s.render.threads_mode='FIXED'; s.render.threads=int(O.get('threads',2))
R=s.render; R.resolution_x,R.resolution_y=W,H; R.use_persistent_data=False; __import__('gc').collect(); vl=s.view_layers[0]; vl.use_pass_z=True; vl.use_pass_mist=False
if 'crop' in O: x0,y0,x1,y1=map(float,O['crop'].split('/')); R.use_border=True; R.use_crop_to_border=True; R.border_min_x,R.border_max_x=x0,x1; R.border_min_y,R.border_max_y=1-y1,1-y0
print('built %.0f s, %d faces'%(time.time()-T0,sum(len(x.data.polygons) for x in s.objects if x.type=='MESH' and x.name[0]!='t'))); T1=time.time(); ims=R.image_settings; base=os.path.splitext(os.path.abspath(OUT))[0]
try: ims.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
ims.file_format='OPEN_EXR_MULTILAYER'; ims.color_depth='16'; ims.exr_codec='ZIP'; R.filepath=base+'.exr'; bpy.ops.render.render(write_still=True); print('rendered %.0f s'%(time.time()-T1))
import finish; finish.run(base,OUT,CAM,O,tgt,lens); print('total %.0f s'%(time.time()-T0))

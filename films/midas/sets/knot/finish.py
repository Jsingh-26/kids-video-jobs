"""From the multilayer EXR to the finished picture: dusty light, grade, grain. Also usable alone, without rendering again:
python finish.py SAVED.exr OUT.png CAMERA [ev=] [keep=] [noair=1]   (default framing only, not pull or cut)"""
import sys,os,bpy,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import exr,air,post
DOOR=dict(DX=-2.25,DW=1.75,DH=3.95,WYH=4.6); KC=np.array([2.55,0.,1.02])
CAMS={'knot':(83,(3.86,1.02,1.545),(2.56,.0,1.103),(2.68,.09,1.13),5.6,.62),'peg':(72,(4.17,.44,1.245),(2.57,.0,1.135),(2.68,.03,1.16),7.,.85),'cart':(39,(3.45,-4.70,1.40),(1.04,0,.90),(1.6,-.3,.9),5.6,.25),'yoke':(48,(3.95,-.95,1.27),(2.42,-.075,.995),(2.72,-.08,1.10),4.,.70),'road':(30,(-1.95,2.12,.42),(.85,.32,.67),(.0,.8,.5),8.,.12),
    'loose':(46,(4.75,1.42,1.42),(2.68,-.20,.57),(2.72,.02,.98),5.6,.70),'pole':(100,(3.10,.58,1.55),(2.605,.004,1.008),(2.633,.0,1.018),9.,-.18),'wheel':(60,(-3.02,2.42,.40),(.10,.55,.44),(-.05,.74,.42),7.1,.20),'macro':(120,(3.22,.66,1.46),(2.655,.095,1.122),(2.670,.115,1.130),9.,.85),'orbit':(56,(0,0,0),(0,0,0),(0,0,0),6.3,.70),
    'top':(50,(2.90,.16,2.20),(2.60,.015,1.05),(2.62,.03,1.16),7.1,.36),'cutlow':(40,(3.30,.78,.235),(2.70,.14,.055),(2.86,.29,.03),5.6,.50),'pegfloor':(85,(3.80,1.42,.50),(2.600,.128,.045),(2.62,.12,.035),7.1,.12),'ruts':(30,(3.30,.74,.33),(9.,.42,.10),(5.0,.75,.0),11.,-.10)}
def orbit(ang):
    """camera on a ring round the knot; 0 = from the pole's end"""
    a=np.radians(ang); d=np.array([np.cos(a),np.sin(a),0.]); return tuple(KC+d*1.62+[0,0,.46]),tuple(KC+[.02,0,.068]),tuple(KC+d*.17+[0,0,.07])
def sun(): d=Vector(KC)-Vector((DOOR['DX'],DOOR['WYH'],2.95)); return np.array(d.normalized())
def run(base,OUT,CAM,O,tgt,lens):
    E=exr.read(base+'.exr'); KP=float(O.get('keep',.16)); q1=[k for k in E if '.Combined.' in k]; q2=[k for k in E if 'Noisy Image.' in k]
    a=sum(m*np.stack([next(E[k] for k in Q if k.endswith('.'+c)) for c in 'RGB'],-1) for m,Q in((1-KP,q1),(KP,q2)))[::-1].astype(np.float32); Z=next(E[k] for k in E if k.split('.')[-2] in('Depth','Z') or k.endswith('Depth.V'))[::-1]; H,W=Z.shape
    if CAM not in('road','wheel','ruts') and O.get('sky','day')=='day' and 'crop' not in O and 'noair' not in O:
        loc=Vector(orbit(float(O.get('ang',0)))[0] if CAM=='orbit' else CAMS[CAM][1]); M=(Vector(tgt)-loc).to_track_quat('-Z','Y').to_matrix().to_4x4(); M.translation=loc; k=KC
        a=air.shaft(a,Z,M,lens,None,(DOOR['DX'],DOOR['DW']/2-.03,DOOR['DH'],DOOR['WYH']),sun(),[] if CAM in('cart','loose','pole','cutlow','pegfloor') else [(k-[.10,0,0],k+[.10,0,0],.155),(k-[0,.78,-.05],k+[0,.78,.05],.045),(k-[1.2,0,.12],k+[.4,0,-.05],.045)],**(dict(density=.030,strength=.50,noise=.22) if CAM=='cart' else dict(density=.020,strength=.42,amb=(.10,.09,.08))))
        if int(O.get('exr',0)): im=bpy.data.images.new('air',W,H,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'; im.pixels.foreach_set(np.concatenate([a,np.ones((H,W,1))],-1).astype(np.float32).ravel()); im.file_format='OPEN_EXR'; im.filepath_raw=base+'_beauty.exr'; im.save()
    if not int(O.get('exr',0)): os.remove(base+'.exr')
    CL=CAM in('knot','peg','yoke','macro','orbit','pole','loose','top','cutlow','pegfloor'); Y=CAM=='yoke'; a=np.maximum(a-(.016 if Y else .004 if CL else 0),0); a=post.finish(np.minimum(a,2.2) if Y else a,1,bloom=.45 if Y else 1.,ev=CAMS[CAM][5]+float(O.get('ev',0)),sat=1.12,grain=.014); post.save(a,OUT,'AgX - High Contrast' if CL else 'AgX - Medium High Contrast')
if __name__=='__main__': O=dict(x.split('=') for x in sys.argv[4:]); O['exr']=1; c=CAMS[sys.argv[3]]; run(os.path.splitext(os.path.abspath(sys.argv[1]))[0],sys.argv[2],sys.argv[3],O,c[2],c[0])

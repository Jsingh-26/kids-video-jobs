"""Small helper that runs beside the renders and saves every picture as soon as it exists. Reads one JSON order per line, answers one JSON line.
 early  raw pictures of a key -> KEY.exr (colour half, paint half, exact depth) + small quick jpg       final  finished key -> look picture, haze, graded small jpg
 seq    one frame of a sea shot -> the same                 tar   everything of a shot into one file     sheet  contact sheet from the small jpgs
Depth keeps 32-bit floats with 14 significant bits (0.006 %): a quarter of the size, and no steps as half floats would give. level 1 = harder compression, level 2 = also without the paint layer."""
import sys,os,json,shutil,tarfile,glob,numpy as np,OpenEXR,cv2
cv2.setNumThreads(1)
def layers(p):
    r={}
    with OpenEXR.File(p) as e:
        for q in e.parts:
            for n,c in q.channels.items(): r[(q.name()+'.'+n if len(e.parts)>1 else n).lower()]=np.asarray(c.pixels)
    return r
def rgb(E,*w):
    for k in sorted(E):
        if any(x in k for x in w) and 'denois' not in k and 'noisy' not in k:
            if E[k].ndim==3: return E[k][...,:3].astype(np.float32)
            if k.endswith('.r'): return np.stack([E[k[:-1]+x] for x in 'rgb'],-1).astype(np.float32)
def depth(E): z=next((v for k,v in sorted(E.items()) if 'depth' in k and 'denois' not in k),None); return None if z is None else (z if z.ndim==2 else z[...,0]).astype(np.float32)
def cut(z,b): z=np.nan_to_num(z,nan=1e10,posinf=1e10); m,e=np.frexp(z); return np.ldexp(np.round(m*2.**b)/2.**b,e).astype(np.float32)
def write(dst,C,D,Z,lv):
    ch={}
    if Z is not None: ch['Depth.Z']=cut(Z,12 if lv else 14)
    for n,q in(('Combined',C),('DiffCol',None if lv>1 else D)):
        if q is not None: ch.update({f'{n}.{x}':np.clip(q[...,i],0,65000).astype(np.float16).copy() for i,x in enumerate('RGB')})
    OpenEXR.File({'compression':OpenEXR.DWAA_COMPRESSION,'dwaCompressionLevel':90. if lv else 45.,'type':OpenEXR.scanlineimage},ch).write(dst+'.part'); os.replace(dst+'.part',dst)
def small(C,dst):
    a=cv2.resize(C,(960,max(1,round(960*C.shape[0]/C.shape[1]))),interpolation=cv2.INTER_AREA); a=a*(.75/max(1e-6,np.percentile(a.max(-1),97))); a=np.clip(a/(1+a*.35),0,1)**(1/2.2); cv2.imwrite(dst,(a[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,85])
def look(src,dst): a=cv2.imread(src); cv2.imwrite(dst,cv2.resize(a,(960,max(1,round(960*a.shape[0]/a.shape[1]))),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,86])
def png(src,dst,lv):
    if lv: cv2.imwrite(dst+'.part.png',cv2.imread(src,cv2.IMREAD_UNCHANGED),[cv2.IMWRITE_PNG_COMPRESSION,9]); os.replace(dst+'.part.png',dst); os.remove(src)
    else: shutil.move(src,dst+'.part'); os.replace(dst+'.part',dst)
def do(o):
    op,lv=o['op'],o.get('level',0)
    if op=='early':
        d,k=o['dst'],o['key']; r=f"{o['src']}/{k}.raw"
        if os.path.exists(f'{d}/{k}.exr') or not os.path.exists(r+'0m.exr'): return {'skipped':1}
        E=layers(r+'0m.exr'); z=depth(layers(r+'z.exr')) if os.path.exists(r+'z.exr') else depth(E); C=rgb(E,'combined'); write(f'{d}/{k}.exr',C,rgb(E,'diffcol','diffuse color'),z,lv); small(C,f'{d}/{k}.jpg')
    if op=='final':
        s,d,k=o['src'],o['dst'],o['key']
        if not os.path.exists(f'{d}/{k}.exr'): E=layers(f'{s}/{k}.exr'); write(f'{d}/{k}.exr',rgb(E,'combined'),rgb(E,'diffcol'),depth(E),lv)
        look(f'{s}/{k}.png',f'{d}/{k}.jpg'); png(f'{s}/{k}.png',f'{d}/{k}.png',lv)
        if os.path.exists(f'{s}/{k}_air.exr'): shutil.move(f'{s}/{k}_air.exr',f'{d}/{k}_air.exr')
        os.path.exists(f'{s}/{k}.exr') and os.remove(f'{s}/{k}.exr')
    if op=='seq':
        s,d,k=o['src'],o['dst'],o['key']; E=layers(s+'.exr'); write(f'{d}/{k}.exr',rgb(E,'combined'),rgb(E,'diffcol','diffuse color') if not lv else None,depth(E),lv); look(s+'.png',f'{d}/{k}.jpg'); png(s+'.png',f'{d}/{k}.png',lv); os.remove(s+'.exr'); open(s+'.png','w').close()      # the empty file tells scene.py that this frame is done
    if op=='tar':
        d,t=o['src'],o['dst']; F=sorted(f for f in os.listdir(d) if '.part' not in f)
        with tarfile.open(t+'.part','a' if os.path.exists(t+'.part') else 'w') as T:
            for f in F: T.add(d+'/'+f,o['id']+'/'+f); os.remove(d+'/'+f)               # one by one, so the disk never holds a shot twice
        os.replace(t+'.part',t); return {'bytes':os.path.getsize(t),'files':len(F)}
    if op=='sheet':
        R=o['rows']; W,H=300,169
        for pg in range(0,len(R),24):
            Q=R[pg:pg+24]; a=np.full((((len(Q)+1)//2)*(H+20),W*6+20,3),24,np.uint8)
            for i,(name,J) in enumerate(Q):
                y,x=(i//2)*(H+20),(i%2)*(W*3+20); cv2.putText(a,name,(x+4,y+14),cv2.FONT_HERSHEY_SIMPLEX,.42,(225,225,225),1,cv2.LINE_AA)
                for q,f in enumerate(J[:3]):
                    if os.path.exists(f): a[y+20:y+20+H,x+q*W:x+q*W+W-2]=cv2.resize(cv2.imread(f),(W-2,H),interpolation=cv2.INTER_AREA)
            cv2.imwrite(f"{o['dst']}-{pg//24+1}.jpg",a,[cv2.IMWRITE_JPEG_QUALITY,84])
        return {}
    return {'bytes':sum(os.path.getsize(f) for f in glob.glob(f"{o['dst']}/{o['key']}[._]*"))}
if __name__=='__main__':
    for l in sys.stdin:
        o=json.loads(l)
        try: r=do(o)
        except Exception as e: r={'error':f'{type(e).__name__}: {e}'[:300]}
        print(json.dumps(dict(r,n=o.get('n'))),flush=True)

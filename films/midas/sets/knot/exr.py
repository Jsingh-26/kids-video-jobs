"""tiny reader for Blender's multilayer EXR (ZIP / ZIPS / none, half or float, one or many parts), so no extra package is needed"""
import struct,zlib,numpy as np
def read(path,want=None):
    d=open(path,'rb').read(); ver=struct.unpack_from('<I',d,4)[0]; multi=bool(ver&0x1000); p=8
    def z(p): e=d.index(b'\0',p); return d[p:e].decode('latin1'),e+1
    parts=[]
    while True:
        h={}
        while d[p]!=0: n,p=z(p); t,p=z(p); s=struct.unpack_from('<i',d,p)[0]; p+=4; h[n]=(t,d[p:p+s]); p+=s
        p+=1
        if not h: break
        ch=[]; b=h['channels'][1]; q=0
        while b[q]!=0: e=b.index(b'\0',q); ch.append((b[q:e].decode(),struct.unpack_from('<i',b,e+1)[0])); q=e+17
        x0,y0,x1,y1=struct.unpack('<4i',h['dataWindow'][1]); parts.append((h.get('name',('',b''))[1].decode(),ch,x1-x0+1,y1-y0+1,h['compression'][1][0],y0))
        if not multi: break
    out={}; L={0:1,2:1,3:16}; tabs=[]
    for nm,ch,w,h_,c,y0 in parts: k=-(-h_//L[c]); tabs.append(struct.unpack_from('<%dQ'%k,d,p)); p+=8*k
    for (nm,ch,w,h_,c,y0),tb in zip(parts,tabs):
        A={k:np.zeros((h_,w),np.float32) for k,_ in ch}
        for o in tb:
            if multi: o+=4
            y,sz=struct.unpack_from('<ii',d,o); b=d[o+8:o+8+sz]; n=min(L[c],h_-(y-y0)); full=n*w*sum(2 if t==1 else 4 for _,t in ch)
            if c and sz<full: a=np.frombuffer(zlib.decompress(b),np.uint8).astype(np.int64); a[1:]-=128; a=np.cumsum(a)&255; a=a.astype(np.uint8); r=np.empty_like(a); m=(len(a)+1)//2; r[0::2]=a[:m]; r[1::2]=a[m:]; b=r.tobytes()
            q=0
            for i in range(n):
                for k,t in ch: s=(2 if t==1 else 4)*w; A[k][y-y0+i]=np.frombuffer(b,'<f2' if t==1 else ('<f4' if t==2 else '<u4'),w,q); q+=s
        for k,v in A.items(): out[k if '.' in k or not nm else nm+'.'+k]=v
    return out

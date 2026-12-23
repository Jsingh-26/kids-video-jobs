"""Small reader for Blender's multi-part, ZIP-packed EXR files (numpy and zlib only)."""
import struct, zlib, numpy as np
def read(path):
    """{part name: (channel names, array h,w,c float32)}"""
    b=open(path,'rb').read(); ver=struct.unpack_from('<I',b,4)[0]; multi=bool(ver&0x1000); p=8; heads=[]
    def cs(p): e=b.index(b'\0',p); return b[p:e].decode('latin1'),e+1
    while True:
        h={}
        while b[p]!=0:
            n,p=cs(p); t,p=cs(p); s=struct.unpack_from('<i',b,p)[0]; p+=4; h[n]=b[p:p+s]; p+=s
        p+=1; heads.append(h)
        if not multi: break
        if b[p]==0: p+=1; break
    out={}; parts=[]
    for h in heads:
        ch=[]; q=0; c=h['channels']
        while c[q]!=0: e=c.index(b'\0',q); n=c[q:e].decode(); t=struct.unpack_from('<i',c,e+1)[0]; ch.append((n,t)); q=e+17
        x0,y0,x1,y1=struct.unpack('<4i',h['dataWindow']); cp=h['compression'][0]; L={0:1,2:1,3:16}[cp]; H=y1-y0+1; parts.append((h.get('name',b'').decode(),ch,x1-x0+1,H,y0,cp,L,(H+L-1)//L))
    off=[]
    for a in parts: off.append(struct.unpack_from('<%dQ'%a[7],b,p)); p+=8*a[7]
    for (name,ch,W,H,y0,cp,L,nc),of in zip(parts,off):
        A=np.zeros((H,W,len(ch)),np.float32); rb=sum((2 if t==1 else 4)*W for _,t in ch)
        for o in of:
            if multi: o+=4
            y,s=struct.unpack_from('<ii',b,o); y-=y0; d=b[o+8:o+8+s]; nl=min(L,H-y); raw=rb*nl
            if s<raw:
                z=np.frombuffer(zlib.decompress(d),np.uint8).astype(np.int32); z=((np.cumsum(z-128)+128)&255).astype(np.uint8); m=(len(z)+1)//2; r=np.empty(len(z),np.uint8); r[0::2]=z[:m]; r[1::2]=z[m:]; d=r.tobytes()
            q=0
            for l in range(nl):
                for i,(_,t) in enumerate(ch):
                    k=2 if t==1 else 4; A[y+l,:,i]=np.frombuffer(d,{0:'<u4',1:'<f2',2:'<f4'}[t],W,q); q+=k*W
        out[name]=([c for c,_ in ch],A)
    return out
def rgb(path,key='Combined'):
    for n,(c,A) in read(path).items():
        s=[x.split('.')[-1] for x in c]
        if (key in n or any(key in x for x in c)): i=[next(k for k,x in enumerate(c) if (key in x or key in n) and x.split('.')[-1]==t) for t in 'RGB']; return A[...,i]
    raise KeyError(key)

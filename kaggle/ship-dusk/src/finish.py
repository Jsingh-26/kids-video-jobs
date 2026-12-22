"""Finish frames while the cards render: grade each one, keep a small file of the raw and cleaned light, drop the big one.
usage: finish.py JOBS OUT SPP_FILE   stops when JOBS/finish_end exists and nothing is left"""
import sys, os, json, glob, time, numpy as np, OpenEXR, post
D,OUT,SF=sys.argv[1:4]; os.makedirs(OUT+'/frames',exist_ok=True); os.makedirs(OUT+'/light',exist_ok=True); seen=set()
while True:
    end=os.path.exists(D+'/finish_end'); new=0
    for m in sorted(glob.glob(D+'/*.done')):
        if m in seen or not os.path.exists(SF): continue
        seen.add(m); new+=1; j=json.load(open(m)); p=f"{D}/{j['id']}.exr"; o=f"{OUT}/frames/{j['frame']:04d}.png"
        if j['spp']!=int(open(SF).read()): os.path.exists(p) and os.remove(p); continue          # a timing frame at other settings
        try:
            f=OpenEXR.File(p); c={q.name():list(q.channels.values())[0].pixels for q in f.parts}; h={'compression':OpenEXR.DWAA_COMPRESSION,'type':OpenEXR.scanlineimage}
            OpenEXR.File(h,{'raw.'+k:c['ViewLayer.Noisy Image'][...,i].copy() for i,k in enumerate('RGB')}|{'clean.'+k:c['ViewLayer.Combined'][...,i].copy() for i,k in enumerate('RGB')}).write(f"{OUT}/light/{j['frame']:04d}.exr")
            post.save(post.finish(post.load(p,.5),j['frame']),o+'.t.png','AgX - Medium High Contrast','16'); os.replace(o+'.t.png',o); os.remove(p); print('FINISHED',j['frame'],flush=True)
        except Exception as e: print('FINISH FAILED',j['frame'],repr(e)[:300],flush=True)
    if end and not new: break
    if not new: time.sleep(1)

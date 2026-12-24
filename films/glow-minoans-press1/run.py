#!/usr/bin/env python3
"""One press: sets Blender up, measures the cards for about ten minutes, picks size and key count by a fixed rule, then works through joblist.json on all cards until the clock ends.
    run.py HOURS          on Kaggle (2x T4); environment for a dry run on any machine: PACK_LOCAL=1 PACK_CARDS=2 PACK_WORK=.. PACK_OUT=.. PACK_PY=python PACK_TINY=1 [PACK_IDS=0-01,1-26] [PACK_MAXKEYS=3]
Every picture is written to the output folder as soon as it is rendered; a finished shot becomes one shots/ID.tar. Start it again on the same folders and it goes on where it stopped.
THE RULE (never stops, only gets smaller). planned: 60 s a room key at 2560 wide, 100 s a sea frame at 1920.
  1. must list = groups 1 to 5 of joblist.json. The first level at which it fits into 95 % of the time left is taken:
     full (single keys 2560 wide) > mixed (2560 only for the moving-sun windows and the 12 best ranked shots) > hd (all 1920) > hd75 (1920, 3/4 of the keys, never under 8) > hd60 (1920, 60 % of the keys, never under 6)
  2. sea frame over 100 s: every 6th frame instead of every 4th; over 150 s: also 1600 wide
  3. a view that fails at 2560 rules out both 2560 levels; nothing measured at all: hd75
  4. a shot that no longer fits before the end is rendered with fewer keys, evenly spread, at least 5; else the next shot that fits is taken."""
import glob,hashlib,json,math,os,queue,re,shutil,statistics,subprocess,sys,threading,time,traceback
E=os.environ; T0=float(E.get('PACK_T0') or time.time()); HOURS=float(sys.argv[1]) if len(sys.argv)>1 else 11.; HERE=os.path.dirname(os.path.abspath(__file__)); LOCAL=E.get('PACK_LOCAL')=='1'; TINY=E.get('PACK_TINY')=='1'
def big():
    c=[]
    for d in('/kaggle/temp','/tmp'):
        try: os.makedirs(d,exist_ok=True); c.append((shutil.disk_usage(d).free,d))
        except OSError: pass
    return max(c)[1]
WORK=E.get('PACK_WORK') or big()+'/pack'; OUT=E.get('PACK_OUT') or '/kaggle/working'; SETS=WORK+'/sets'; VENV=WORK+'/venv'; PY=E.get('PACK_PY') or VENV+'/bin/python'; LIMIT=float(E.get('PACK_LIMIT_GB') or 19.)*1e9
END=T0+HOURS*3600; MARGIN=min(900,.08*HOURS*3600); STOP=END-MARGIN; KEYS=OUT+'/keys'; [os.makedirs(d,exist_ok=True) for d in(WORK,KEYS,OUT+'/shots',OUT+'/look',OUT+'/logs')]
LK=threading.RLock(); LOG=open(OUT+'/log.txt','a'); PROCS=set()
def say(*x):
    s='[%6.2f h] '%((time.time()-T0)/3600)+' '.join(map(str,x))
    with LK: print(s,flush=True); LOG.write(s+'\n'); LOG.flush()
def save(p,o):
    with LK: t=json.dumps(o,indent=1); open(p+'.tmp','w').write(t); os.replace(p+'.tmp',p)
REP=dict(hours=HOURS,started_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(T0)),stages={},shots={},failed=[]); STATE=json.load(open(OUT+'/state.json')) if os.path.exists(OUT+'/state.json') else dict(done={}); 
def report(): REP['elapsed_h']=round((time.time()-T0)/3600,3); save(OUT+'/report.json',REP); save(OUT+'/state.json',STATE)
def sh(cmd,cwd=None,env=None,check=True,name=None,timeout=None):
    t=time.time(); say('$',cmd if isinstance(cmd,str) and len(cmd)<240 else (name or str(cmd)[:240]))
    try: r=subprocess.run(cmd,shell=isinstance(cmd,str),cwd=cwd,env=env,capture_output=True,text=True,timeout=timeout); o,rc=(r.stdout or '')+(r.stderr or ''),r.returncode
    except subprocess.TimeoutExpired: o,rc='timed out',124
    if rc: say('  rc',rc,o.strip()[-1500:])
    if rc and check: raise RuntimeError('failed: '+str(name or cmd)[:200])
    return rc,o,time.time()-t
# ------------------------------------------------------------ set-up
def cards():
    if E.get('PACK_CARDS'): return list(range(int(E['PACK_CARDS'])))
    rc,o,_=sh('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader',check=False); g=[l for l in o.splitlines() if l.strip()] if not rc else []; REP['cards']=g; return list(range(len(g)))
def blender():
    t=time.time()
    if not LOCAL: sh('(apt-get -qq update && apt-get -qq install -y libegl1 libgl1 libgles2 libglvnd0 libxkbcommon0 libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6 gcc) > /dev/null 2>&1',check=False)
    if not E.get('PACK_PY') and not os.path.exists(PY):
        sh('pip -q install uv',check=False); sh(f'uv venv -q -p 3.13 {VENV}'); pins=open(HERE+'/pins.txt').read().split()
        if sh(f'uv pip install -q -p {PY} '+' '.join(pins),check=False)[0]: sh(f'uv pip install -q -p {PY} '+' '.join(p if p.startswith('bpy') else p.split('==')[0] for p in pins))
    sh([PY,'-c','import bpy,scipy,cv2,OpenEXR,PIL; print(bpy.app.version_string)'],name='import test'); REP['stages']['blender_s']=round(time.time()-t)
def probe(card):
    for dev,dn in ([('CPU',0)] if LOCAL else [('OPTIX',1),('OPTIX',0),('CUDA',1),('CUDA',0)]):
        rc,o,s=sh([PY,'-W','ignore',HERE+'/probe.py',dev,str(dn),f'{WORK}/probe{card}.png'],env=dict(E,CUDA_VISIBLE_DEVICES=str(card)),check=False,name=f'probe card {card} {dev} denoiser on card {dn}',timeout=600)
        if not rc: say('CARD',card,dev,'denoiser on card' if dn else 'denoiser on processor','%.0fs'%s); return dev,dn
    return None
def textures(set_):
    """the painted textures are made here by the sets' own scripts, so no picture has to be shipped"""
    d=SETS+'/'+set_; t=time.time(); want=EXPECT.get(set_,{}); scripts=want.get('scripts',[])
    for s in scripts:
        ok=f'{d}/.done_{s}'
        if os.path.exists(ok): continue
        if not sh([PY,'-W','ignore']+s.split(),cwd=d,env=dict(E,OMP_NUM_THREADS='2'),check=False,name=f'{set_}: {s}',timeout=3000)[0]: open(ok,'w').close()
    miss=[f for f in want.get('files',[]) if not os.path.exists(f'{d}/{f}')]; REP['stages'][f'textures_{set_}_s']=round(time.time()-t)
    if miss: say('WARNING',set_,'textures missing after baking:',miss); REP['stages'][f'textures_{set_}_missing']=miss
VLOCK={}; 
def variant(args,w,h):
    """skysea keeps its baked cloud beside its code, one file per phase: every different view gets its own copy, so two cards never write the same file"""
    v=hashlib.md5(' '.join(args+[str(w)]).encode()).hexdigest()[:8]; d=f'{SETS}/skysea_{v}'
    with LK: lock=VLOCK.setdefault(v,threading.Lock())
    with lock:
        if not os.path.exists(d+'/.baked'):
            if not os.path.exists(d): shutil.copytree(SETS+'/skysea',d,ignore=shutil.ignore_patterns('skysea_*','__pycache__')); os.makedirs(d+'/baked',exist_ok=True)
            rc,o,s=sh([PY,'-W','ignore',HERE+'/prebake.py',d]+args+['--w',str(w),'--h',str(h),'--threads',str(os.cpu_count() or 4)],check=False,name='bake '+' '.join(args),timeout=5400); say('BAKED','%.0fs'%s,' '.join(args)); open(d+'/.baked','w').close()
    return d
baked=lambda args,w:os.path.exists(f"{SETS}/skysea_{hashlib.md5(' '.join(args+[str(w)]).encode()).hexdigest()[:8]}/.baked")
# ------------------------------------------------------------ saving
class Packer:
    """one process that turns raw pictures into small files, in the order they come"""
    def __init__(s): s.q=queue.Queue(); s.busy=0; s.used=0; s.level=0; s.start(); threading.Thread(target=s.loop,daemon=True).start()
    def start(s): s.p=subprocess.Popen(['nice','-n','5',PY,HERE+'/packer.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(OUT+'/logs/packer.txt','a'),text=True)
    def put(s,cb=None,**o): s.q.put((o,cb))
    def loop(s):
        while True:
            o,cb=s.q.get(); o['level']=s.level
            try: s.p.stdin.write(json.dumps(o)+'\n'); s.p.stdin.flush(); r=json.loads(s.p.stdout.readline())
            except Exception as e: r={'error':repr(e)}; s.p.kill(); s.start()
            if r.get('error') and o['op']!='early': say('PACKER',o['op'],o.get('key',''),r['error'])
            try: cb and cb(r)
            except Exception: say('PACKER callback',traceback.format_exc()[-600:])
            s.q.task_done()
    def wait(s): s.q.join()
def folder_size(): return sum(os.path.getsize(os.path.join(d,f)) for d,_,F in os.walk(OUT) for f in F if os.path.exists(os.path.join(d,f)))
def watch():
    """every minute: output size against the limit, free disk, card load. Compresses harder at 60 % and 82 %, takes no new shot at 96 %"""
    n=0
    while True:
        try:
            u=folder_size(); fr=shutil.disk_usage(OUT).free; PK.used=u; lv=2 if u>.82*LIMIT or fr<6e9 and not LOCAL else 1 if u>.6*LIMIT else 0
            if lv>PK.level: say('DISK output %.1f GB, free %.1f GB: compression level %d'%(u/1e9,fr/1e9,lv)); PK.level=lv; REP['disk_level']=lv
            if n%5==0:
                o='' if LOCAL else sh_q('nvidia-smi --query-gpu=utilization.gpu,memory.used,temperature.gpu --format=csv,noheader,nounits'); say('PULSE output %.2f GB, free %.1f GB, save queue %d, cards %s, load %.1f'%(u/1e9,fr/1e9,PK.q.qsize(),o.replace('\n',' | '),os.getloadavg()[0])); report()
        except Exception as e: say('watch',e)
        n+=1; time.sleep(60 if not TINY else 10)
def sh_q(c): return subprocess.run(c,shell=True,capture_output=True,text=True).stdout.strip()
full=lambda:PK.used>.96*LIMIT or shutil.disk_usage(OUT).free<(2e9 if not LOCAL else 3e8)
# ------------------------------------------------------------ one job on one card
R_=dict(built=re.compile(r'scene ready after (\d+)s|BUILT ([\d.]+)s'),pic=re.compile(r'\[keys\] (k\d+) s=[\d.]+ (picture|air) ([\d.]+)s'),fin=re.compile(r'\[keys\] (k\d+) finished'),rend=re.compile(r'^RENDER ([\d.]+)s'),seq=re.compile(r'^ev .* total [\d.]+s (\S+\.png)'))
SPEED={}                                                                           # measured seconds: (set, width) -> list, and ('build', set) -> list
def learn(k,v): 
    with LK: SPEED.setdefault(k,[]).append(v); SPEED[k]=SPEED[k][-24:]
def cost(set_,w):
    m={q:statistics.median(v) for (s,q),v in SPEED.items() if s==set_}
    if not m: m={q:statistics.median(v)*(.5 if set_.startswith('objects') else 1) for (s,q),v in SPEED.items() if s in('akrotiri','palace')} if set_!='skysea' else {}     # objects are not in the speed test: planned at a third of a room key, counted as half
    if not m: return (100. if set_=='skysea' else 60.*(w/2560)**1.2)*(.05 if TINY else 1)
    if w in m: return m[w]
    q=min(m,key=lambda x:abs(x-w)); return m[q]*(RATIO if w>q else 1/RATIO) if abs(w-q)>300 else m[q]
RATIO=1.6; GATING=False
build=lambda s:statistics.median(SPEED.get(('build',s)) or [90. if not TINY else 20.])
def names(j): return ['k%02d'%i for i in j['only']] if j['kind']=='keys' else [f"{r['tag']}{f:04d}" for r in j['runs'] for f in range(r['frames'][0],r['frames'][1]+1,r['frames'][2])]
def have(j): d=STATE['done'].get(j['id'],{}); return set(d.get('keys',[])) if d.get('sig')==j['sig'] and d.get('w')==j['w'] and d.get('K')==j.get('K') else set()
def mark(j,k):
    with LK:
        d=STATE['done'].get(j['id'])
        if not d or (d['sig'],d['w'],d.get('K'))!=(j['sig'],j['w'],j.get('K')): d=STATE['done'][j['id']]=dict(sig=j['sig'],w=j['w'],K=j.get('K'),code=CODE.get(j['set']),keys=[],**({'gate':True} if GATING else {}))
        if not GATING: d.pop('gate',None)
        if k not in d['keys']: d['keys'].append(k)
def follow(cmd,cwd,env,log,line,end):
    """start a render, hand every line to line(), kill it at the end or after 25 silent minutes"""
    p=subprocess.Popen(cmd,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace'); PROCS.add(p); last=[time.time()]; tail=[]; why=[]
    def guard():
        while p.poll() is None:
            if time.time()>end or time.time()-last[0]>1500: why.append('time' if time.time()>end else 'silent 25 min'); p.kill(); return
            time.sleep(1)
    threading.Thread(target=guard,daemon=True).start()
    with open(log,'a') as f:
        for l in p.stdout: last[0]=time.time(); f.write(l); f.flush(); tail=(tail+[l])[-25:]; line(l.rstrip())
    p.wait(); PROCS.discard(p); return p.returncode,''.join(tail)[-1500:],(why or [''])[0]
def own(card):
    """a set that keeps a shape cache beside its code gets one copy per card; the big painted textures are only linked"""
    d=f'{WORK}/sets{card}'; os.makedirs(d,exist_ok=True)
    for s in os.listdir(SETS):
        if s.startswith('skysea_') or os.path.exists(f'{d}/{s}'): continue
        if s in('akrotiri','palace','skysea'): os.symlink(f'{SETS}/{s}',f'{d}/{s}')
        else: shutil.copytree(f'{SETS}/{s}',f'{d}/{s}')
    return d
def render(j,card,dev,until,gate=False,todo=None):
    """todo: picture names still to make. Returns (ok, list of seconds per picture)"""
    id_,set_,w,h=j['id'],j['set'],j['w'],j['h']; dst=KEYS+'/'+id_; tmp=f"{WORK}/tmp/{id_}_{w}"; os.makedirs(dst,exist_ok=True); os.makedirs(tmp,exist_ok=True); times=[]; t0=time.time(); st={}; spp=2 if TINY else j['spp']; bytes_=[0]
    env=dict(E,CUDA_VISIBLE_DEVICES=str(card),PACK_DNGPU=str(dev[1]),AK_CACHE=f'{WORK}/geo{card}',PYTHONUNBUFFERED='1',OMP_NUM_THREADS='4'); thr=str(max(2,min(4,os.cpu_count() or 4)) if not LOCAL else 2); log=f"{OUT}/logs/{id_}{'_gate' if gate else ''}.txt"
    def saved(k): return lambda r:(mark(j,k),bytes_.__setitem__(0,bytes_[0]+r.get('bytes',0))) if 'error' not in r else None
    def pic(s):
        times.append(s); len(times)>1 and learn((set_,w),s)                         # the first picture also builds the ray tree and loads the kernels
    if j['kind']=='keys':
        pf=f'{tmp}/path.json'; json.dump(dict(j['path'],keys=j['K']),open(pf,'w')); only=','.join(str(int(k[1:])) for k in todo); os.path.exists(tmp+'/keys.json') and os.remove(tmp+'/keys.json')
        for k in todo:                                                             # a picture whose finish was cut off is done again from its raw files
            if os.path.exists(f'{tmp}/{k}.png') and not os.path.exists(f'{tmp}/{k}.exr'): os.remove(f'{tmp}/{k}.png')
        def line(l):
            m=R_['built'].search(l)
            if m and 'b' not in st: st['b']=float(m[1] or m[2]); learn(('build',set_),st['b'])
            m=R_['pic'].search(l)
            if m:
                st[m[1]]=st.get(m[1],0)+float(m[3])
                if m[2]=='picture': PK.put(op='early',src=tmp,dst=dst,key=m[1]); st['last']=m[1]; pic(float(m[3]))
                else: st.setdefault('air',[]).append(float(m[3]))
            m=R_['fin'].search(l)
            if m: 'f' in st and learn(('finish',set_),time.time()-st['f']); st['f']=time.time(); PK.put(saved(m[1]),op='final',src=tmp,dst=dst,key=m[1])
        cmd=lambda o,left:[PY,'-W','ignore',HERE+'/rk.py',HERE+'/render_keys.py',pf,tmp,'--dev',dev[0],'--spp',str(spp),'--w',str(w),'--h',str(h),'--threads',thr,'--sets',own(card),'--only',o,'--time',str(max(5,int(left)))]
        rc,tail,why=follow(cmd(only,until-time.time()),HERE,env,log,line,until+MARGIN*.45)
        if rc in(3,-9) or why:                                                     # the clock ran out: finish the pictures whose light is already rendered
            raw=[k for k in todo if os.path.exists(f'{tmp}/{k}.raw0.exr') and not os.path.exists(f'{tmp}/{k}.png')]
            if raw and time.time()<END-MARGIN*.25: say('finishing',len(raw),'pictures of',id_); rc,tail,why=follow(cmd(','.join(str(int(k[1:])) for k in raw),END-time.time()-MARGIN*.17),HERE,env,log,line,END-MARGIN*.17)
        if st.get('air') and SPEED.get((set_,w)): learn(('air',set_),statistics.median(st['air']))
        PK.wait() if gate else None
        if os.path.exists(tmp+'/keys.json'): shutil.copy(tmp+'/keys.json',dst+'/keys.json')
    else:
        rc,tail,why=0,'',''
        for r in j['runs']:
            a,b,c=r['frames']; mine=[f for f in range(a,b+1,c) if f"{r['tag']}{f:04d}" in todo]
            if not mine or time.time()>until: continue
            d=variant(r['args'],w,h); base=f"{tmp}/{r['tag']}"; F0=set(range(a,b+1,c))-set(mine); [open(f'{base}_{f:04d}.png','w').close() for f in F0]
            for f in mine: os.path.exists(f'{base}_{f:04d}.png') and os.remove(f'{base}_{f:04d}.png')
            def line(l):
                m=R_['built'].search(l)
                if m: st['t']=time.time(); 'b' in st or (st.__setitem__('b',float(m[1] or m[2])),learn(('build',set_),st['b']))
                m=R_['seq'].match(l)
                if m: k=r['tag']+os.path.basename(m[1])[-8:-4]; pic(time.time()-st.get('z',st.get('t',time.time()))); st['z']=time.time(); PK.put(saved(k),op='seq',src=m[1][:-4],dst=dst,key=k)
            rc,tail,why=follow([PY,'-W','ignore',d+'/scene.py',base+'.png']+r['args']+['--frames',f'{a},{b},{c}','--w',str(w),'--h',str(h),'--spp',str(spp),'--exr','--dev',dev[0],'--threads',thr],d,env,log,line,until); st.pop('z',None)
            if rc and not why: break
    done=len([1 for k in todo if k in have(j)]); q=REP['shots'].setdefault(id_,dict(rank=j['rank'],set=set_,sec=j['sec'],w=w,h=h,spp=spp,K=j.get('K'),runs=[])); q.update(w=w,h=h,K=j.get('K')); m=round(statistics.median(times[1:] or times),1) if times else None
    q['runs'].append(dict(part=j.get('part',0),card=card,asked=len(todo),rendered=len(times),build_s=st.get('b'),first_s=times and round(times[0],1),key_s=m,air_s=st.get('air') and round(statistics.median(st['air']),1),wall_s=round(time.time()-t0),rc=rc,**({'gate':True} if gate else {}),**({'why':why} if why else {}))); q['bytes']=q.get('bytes',0)+bytes_[0]; report()
    ok=len(times)>0 or not todo or (rc==0); say('GATE' if gate else 'JOB',id_,f'card {card} {w}x{h} pictures {len(times)}/{len(todo)} build {st.get("b")}s key {m}s wall {time.time()-t0:.0f}s rc {rc} {why}')
    if rc and rc!=3 and not why: say('  last lines:',tail[-900:]); 
    return (rc in(0,3) or bool(why)) and len(times)>0,times
# ------------------------------------------------------------ the rule
def size(j,level):
    """sets width, height, key count of a job for a level"""
    if j['kind']=='keys':
        b=j.get('sizec')=='B'; big_=b and (level=='full' or level=='mixed' and (j['rank']<=12 or j['group'] in(0,2))); j['w']=2560 if big_ else 1920; K=j['path']['keys']; f={'hd75':.75,'hd60':.6}.get(level,1)
        if b: j['K']=K if f==1 else max(min(K,8 if f==.75 else 6),round(K*f)); j['only']=j['only0'] if j['K']==K else list(range(j['K']))
        else: j['K']=K; o=j['only0']; n=max(6,round(len(o)*f)); j['only']=o if f==1 or n>=len(o) else sorted({o[round(i*(len(o)-1)/(n-1))] for i in range(n)})
    else:
        j['w']=1600 if SEA['small'] else 1920; j['K']=None; j['runs']=[dict(r,frames=[r['frames'][0],r['frames'][1],round(r['frames'][2]*SEA['step']) if r['frames'][2]>1 else 1]) for r in j['runs0']]
    if TINY: j['w']=round(j['w']/12/8)*8
    d=STATE['done'].get(j['id'])                                                    # a shot begun earlier goes on in the size it was begun in
    if d and d['sig']==j['sig'] and not d.get('gate'):
        j['w']=d['w']
        if j['kind']=='keys' and j['K']!=d['K']: j['K']=d['K']; j['only']=list(range(d['K']))
    j['h']=round(j['w']*9/16/2)*2; dark=j['kind']=='keys' and any(x in j['path']['args'] for x in('lamps','night','ashdark','packed','--lamp')); j['spp']=128 if j['set']=='skysea' else 96 if dark or j['set'].startswith('objects') else 48
    if E.get('PACK_MAXKEYS') and j['kind']=='keys': j['only']=j['only'][:int(E['PACK_MAXKEYS'])]
    if E.get('PACK_MAXKEYS') and j['kind']=='seq': j['runs']=[dict(r,frames=[r['frames'][0],min(r['frames'][1],r['frames'][0]+r['frames'][2]*(int(E['PACK_MAXKEYS'])-1)),r['frames'][2]]) for r in j['runs']]
SEA=dict(step=1,small=False)
def est(j,n=None): n=len(names(j)) if n is None else n; g=lambda k,d:statistics.median(SPEED.get((k,j['set'])) or [d]); return build(j['set'])*1.3+n*(cost(j['set'],j['w'])+g('air',0)+(0 if j['kind']=='seq' else g('finish',6 if not TINY else 1)))
def choose(jobs,n,bad):
    """rule 1 to 3"""
    left=(STOP-time.time())*n*.95; rows=[]; s=cost('skysea',1920 if not TINY else 160); SEA.update(step=1.5 if s>100 else 1,small=s>150); pick=None
    for lv in('full','mixed','hd','hd75','hd60'):
        for j in jobs: size(j,lv)
        need=sum(est(j,len(set(names(j))-have(j))) for j in jobs if j['must']); rows.append((lv,round(need/60))); pick=pick or (lv if need<=left and not(bad and lv in('full','mixed')) else None)
    lv=pick or 'hd60'
    if not [k for k in SPEED if k[0] in('akrotiri','palace')]: lv='hd75'
    [size(j,lv) for j in jobs]; REP['rule']=dict(level=lv,card_min_left=round(left/60),need_card_min=dict(rows),sea=dict(SEA),sea_frame_s=round(s,1),planned=dict(room_key_2560_s=60,sea_frame_1920_s=100),speed={f'{a} {b}':round(statistics.median(v),1) for (a,b),v in SPEED.items()}); say('RULE',json.dumps(REP['rule'])); return lv
def gate(L,C):
    """three real keys each: window 1920 and 2560, hall 2560, sky and sea 1920"""
    global RATIO,GATING; GATING=True; t=time.time(); g=L['gate']; J=L['jobs']; bad=[]; Q={0:[],1:[]}; until=min(time.time()+1500,STOP)
    for j in J: size(j,'full')
    if g.get('window') is not None: Q[0]+=[(J[g['window']],None),(dict(J[g['window']]),1920)]
    if g.get('hall') is not None: Q[1]+=[(J[g['hall']],None)]
    if g.get('ship30') is not None: Q[1]+=[(J[g['ship30']],None)]
    def go(cs,q):
        for j,w in q:
            if w: j['w']=round(w/(12*8 if TINY else 1))*(8 if TINY else 1); j['h']=round(j['w']*9/16/2)*2; j['id']+='-1920'
            n=names(j); todo=[k for k in ([n[0],n[len(n)//2],n[-1]] if j['kind']=='keys' else n[:3])]; todo=list(dict.fromkeys(todo)); jj=dict(j)
            if j['kind']=='seq': r=j['runs'][0]; jj['runs']=[dict(r,frames=[r['frames'][0],r['frames'][0]+2*r['frames'][2],r['frames'][2]])]
            ok,ts=render(jj,cs[0],cs[1],until,True,[k for k in todo if k not in have(j)] or todo[:1])
            if not ok and j['w']>1920 and j['kind']=='keys': bad.append(j['id'])
    if len(C)>1: ts=[threading.Thread(target=go,args=(C[i],Q[i])) for i in(0,1)]; [x.start() for x in ts]; [x.join() for x in ts]
    else: go(C[0],Q[0]+Q[1])
    PK.wait(); GATING=False; W=[2560,1920] if not TINY else [216,160]; a,b=(SPEED.get(('akrotiri',w)) for w in W); RATIO=max(1.05,min(2.2,statistics.median(a)/max(1e-3,statistics.median(b)))) if a and b else 1.6; REP['stages']['gate_s']=round(time.time()-t); say('GATE done in %.0fs, one key at 2560 costs %.2f times one at 1920'%(time.time()-t,RATIO)); return bad
def bench(L,C):
    """two measurements for the next runs: window keys at 64 and 320 samples, and the same keys with the scene kept loaded or not. Pictures go to bench/, never into the film"""
    g=L['gate']; J=L['jobs']; w,h=(1920,1080) if not TINY else (160,90); res={}; until=min(time.time()+1500,STOP)
    if g.get('window') is None or g.get('hall') is None: return
    plan=[[('window',64,1),('window',320,1)],[('hall',48,1),('hall',48,0)],[('window',48,1),('window',48,0)]]; q=[x for x in plan]; lk=threading.Lock()
    def go(c):
        while True:
            with lk:
                if not q: return
                todo=q.pop(0)
            for nm,spp,per in todo:
                j=J[g[nm]]; K=j['path']['keys']; tag=f'{nm}_{spp}_{"kept" if per else "reloaded"}'; d=f'{OUT}/bench/{tag}'; os.makedirs(d,exist_ok=True); pf=d+'/path.json'; json.dump(j['path'],open(pf,'w')); ts=[]
                env=dict(E,CUDA_VISIBLE_DEVICES=str(c[0]),PACK_DNGPU=str(c[1][1]),AK_CACHE=f'{WORK}/geo{c[0]}',PYTHONUNBUFFERED='1',OMP_NUM_THREADS='4',RK_PERSIST=str(per)); t=time.time()
                def line(l):
                    m=R_['pic'].search(l)
                    if m and m[2]=='picture': ts.append(float(m[3]))
                rc,tail,why=follow([PY,'-W','ignore',HERE+'/rk.py',HERE+'/render_keys.py',pf,d,'--dev',c[1][0],'--spp',str(spp if not TINY else 2),'--w',str(w),'--h',str(h),'--threads','4' if not LOCAL else '2','--sets',own(c[0]),'--only',f'0,{K//2},{K-1}','--time',str(max(5,int(until-time.time())))],HERE,env,f'{OUT}/logs/bench_{tag}.txt',line,until)
                res[tag]=dict(seconds=[round(x,1) for x in ts],wall_s=round(time.time()-t),rc=rc); say('BENCH',tag,res[tag]); REP['bench']=res; report()
                for f in glob.glob(d+'/*.exr'): os.remove(f)
    T=[threading.Thread(target=go,args=(c,)) for c in C]; [t.start() for t in T]; [t.join() for t in T]
# ------------------------------------------------------------ the queue
def close(id_,jobs):
    """a shot with all its keys becomes one file"""
    mine=[j for j in jobs if j['id']==id_]
    if all(set(names(j))<=have(j) for j in mine): pack_shot(id_,mine[0]); return True
def pack_shot(id_,j):
    d=KEYS+'/'+id_
    if not os.path.isdir(d): return
    F=sorted(glob.glob(d+'/[a-z]*.jpg'))
    for q,f in zip('abc',[F[0],F[len(F)//2],F[-1]] if F else []): shutil.copy(f,f'{OUT}/look/{id_}{q}.jpg')
    if any(f.endswith('.exr') for f in os.listdir(d)): PK.put(lambda r,d=d:(REP['shots'].setdefault(id_,{}).update(tar_mb=round(r.get('bytes',0)/1e6,1)),os.path.isdir(d) and not os.listdir(d) and os.rmdir(d)),op='tar',id=id_,src=d,dst=f'{OUT}/shots/{id_}.tar' if not os.path.exists(f'{OUT}/shots/{id_}.tar') else f'{OUT}/shots/{id_}.{int(time.time())}.tar')
def sheet(L):
    I=dict.fromkeys(j['id'] for j in L['jobs']); rows=[]
    for i in I:
        f=[f'{OUT}/look/{i}{q}.jpg' for q in 'abc']; f=f if os.path.exists(f[0]) else (lambda g:[g[0],g[len(g)//2],g[-1]] if g else [])(sorted(glob.glob(f'{KEYS}/{i}/[a-z]*.jpg')))
        s=REP['shots'].get(i,{}); r=[x for x in s.get('runs',[]) if x.get('key_s')]; n=len(STATE['done'].get(i,{}).get('keys',[]))
        if f: rows.append((f"{i}  {s.get('set','')} {n} pictures {s.get('w','')} wide"+(f"  {r[-1]['key_s']} s each" if r else ''),f))
    if rows: PK.put(op='sheet',rows=rows,dst=OUT+'/contact')
def main():
    global PK,EXPECT,CODE; L=json.load(open(HERE+'/joblist.json')); EXPECT=json.load(open(HERE+'/expected.json')); CODE=EXPECT.pop('code',{}); ids=E.get('PACK_IDS')
    for k,v in L.get('done',{}).items():                                           # from earlier presses: whole shots count whatever changed since, halves only if the set is the same
        for x in v:
            mine=[j for j in L['jobs'] if j['id']==k]; n=x.get('K') if x.get('K') else sum(j['pics'] for j in mine)
            if mine and x['sig']==mine[0]['sig'] and (len(x['keys'])>=n or x.get('code')==CODE.get(mine[0]['set'])): STATE['done'].setdefault(k,x)
    if ids: keep=ids.split(','); G={k:v is not None and L['jobs'][v]['id'] for k,v in L['gate'].items()}; L['jobs']=[j for j in L['jobs'] if j['id'] in keep]; L['gate']={k:next((q for q,j in enumerate(L['jobs']) if j['id']==i),None) for k,i in G.items()}
    for j in L['jobs']: j['only0'],j['runs0']=j.get('only'),j.get('runs')
    say('START',HOURS,'hours,',len(L['jobs']),'jobs'); n=cards(); say('cards',n,REP.get('cards')); os.path.exists(SETS) or shutil.copytree(HERE+'/sets',SETS); blender(); PK=Packer(); threading.Thread(target=watch,daemon=True).start()
    if not n and not LOCAL: raise SystemExit('no graphics card in this session')
    C=[]; T=[threading.Thread(target=lambda c=c:(lambda d:d and C.append((c,d)))(probe(c))) for c in n]+[threading.Thread(target=textures,args=(s,)) for s in EXPECT if any(j['set']==s for j in L['jobs'])]
    g=L['gate'].get('ship30')
    if g is not None: size(L['jobs'][g],'full'); T.append(threading.Thread(target=variant,args=(L['jobs'][g]['runs'][0]['args'],L['jobs'][g]['w'],L['jobs'][g]['h'])))
    [t.start() for t in T]; [t.join() for t in T]; C.sort(); REP['devices']=C; report(); say('PREP done',REP['stages'],'cards',C)
    if not C: raise SystemExit('no card renders the probe')
    old=STATE.get('speed')
    if old: [SPEED.__setitem__(tuple(k),v) for k,v in old]; say('speed test already done, going on')
    bad=[] if old else gate(L,C)
    if not old:
        try: bench(L,C)
        except Exception as e: say('BENCH failed, going on:',repr(e)[:300])
    STATE['speed']=[[list(k),v] for k,v in SPEED.items()]; lv=choose(L['jobs'],len(C),bad); jobs=L['jobs']; ORDER_=list(range(len(jobs))); taken=set(); fails={}; REP['jobs']=len(jobs)
    for j in jobs:                                                                  # speed-test pictures that no longer fit the chosen size leave the shot folder
        d=STATE['done'].get(j['id'])
        if d and (d['sig'],d['w'],d['K'])!=(j['sig'],j['w'],j.get('K')) and os.path.isdir(KEYS+'/'+j['id']): os.makedirs(OUT+'/gate',exist_ok=True); shutil.rmtree(f"{OUT}/gate/{j['id']}",ignore_errors=True); shutil.move(KEYS+'/'+j['id'],f"{OUT}/gate/{j['id']}"); STATE['done'].pop(j['id'])
    extra=KEYS+'/'+(jobs[L['gate']['window']]['id'] if L['gate'].get('window') is not None else '')+'-1920'
    if os.path.isdir(extra): os.makedirs(OUT+'/gate',exist_ok=True); shutil.rmtree(OUT+'/gate/'+os.path.basename(extra),ignore_errors=True); shutil.move(extra,OUT+'/gate/'); STATE['done'].pop(os.path.basename(extra),None)
    report()
    def bakes():
        for j in [j for j in jobs if j['kind']=='seq']:
            for r in j['runs']:
                if time.time()>STOP-600: return
                baked(r['args'],j['w']) or variant(r['args'],j['w'],j['h'])
    threading.Thread(target=bakes,daemon=True).start()
    def take():
        with LK:
            left=STOP-time.time(); wait=None; blocked=False
            if left<(60 if not TINY else 5) or full(): return None
            for i in ORDER_:
                j=jobs[i]
                if i in taken: continue
                if fails.get(j['set'],0)>=6 and not AGAIN: blocked=True; continue
                if any(k!=i and jobs[k]['id']==j['id'] for k in BUSY): continue    # two passes of one shot never run side by side
                todo=[k for k in names(j) if k not in have(j)]
                if not todo: taken.add(i); continue
                if j['kind']=='seq' and not baked(j['runs'][0]['args'],j['w']): wait=i if wait is None else wait; continue
                n_=int((left-build(j['set'])*1.3)/max(1e-3,est(j,1)-est(j,0)))
                if n_<len(todo):
                    if n_<min(5,len(todo)): continue
                    if j['kind']=='keys': todo=list(dict.fromkeys(todo[round(q*(len(todo)-1)/(n_-1))] for q in range(n_))); say('SHORT',j['id'],'only',len(todo),'pictures fit')
                taken.add(i); BUSY.add(i); return i,todo
            if wait is not None: j=jobs[wait]; taken.add(wait); BUSY.add(wait); return wait,[k for k in names(j) if k not in have(j)]
            if blocked and not BUSY: say('a set that failed 6 times in a row gets one more round, nothing else is left'); AGAIN.append(1)
        return take() if blocked and AGAIN and not BUSY else None
    BUSY=set(); AGAIN=[]
    def worker(card,dev):
        while True:
            q=take()
            if q is None:
                if BUSY and time.time()<STOP-600 and any(i not in taken for i in ORDER_): time.sleep(5); continue
                return
            i,todo=q; j=jobs[i]
            try:
                ok,_=render(j,card,dev,STOP,todo=todo)
                if not ok and time.time()<STOP-300:
                    d2=('CUDA',dev[1]) if dev[0]=='OPTIX' else dev; say('RETRY',j['id'],d2); ok,_=render(j,card,d2,STOP,todo=[k for k in todo if k not in have(j)] or todo[:1])
                fails[j['set']]=0 if ok else fails.get(j['set'],0)+1
                if not ok: REP['failed'].append(j['id'])
            except Exception: say('ERROR',j['id'],traceback.format_exc()[-1500:]); REP['failed'].append(j['id'])
            finally:
                PK.wait(); BUSY.discard(i)
                with LK: close(j['id'],jobs); len(taken)%6==0 and sheet(L)
    W=[threading.Thread(target=worker,args=c) for c in C]; [w.start() for w in W]; [w.join() for w in W]
def finish():
    """always: pack what is there, the table, the contact sheet"""
    L=json.load(open(HERE+'/joblist.json')); [p.kill() for p in list(PROCS)]
    if 'PK' in globals(): PK.wait(); sheet(L); [pack_shot(i,None) for i in sorted(os.listdir(KEYS))]; PK.wait(); [os.rmdir(KEYS+'/'+i) for i in os.listdir(KEYS) if not os.listdir(KEYS+'/'+i)]; PK.used=folder_size()
    tot={}; rows=['shot,rank,set,film_s,pictures_done,pictures_planned,keys_on_path,w,h,spp,build_s,s_per_key,air_s,card_s,MB,status']; M={}
    for j in L['jobs']: M.setdefault(j['id'],[0,j])[0]+=j['pics']
    for i,(n,j) in M.items():
        s=REP['shots'].get(i,{}); r=s.get('runs',[]); d=len(STATE['done'].get(i,{}).get('keys',[])); f=lambda k:next((x[k] for x in reversed(r) if x.get(k)),''); planned=(s.get('K') if j.get('sizec')=='B' and s.get('K') else n); st='complete' if d>=planned else 'partial' if d else 'failed' if i in REP['failed'] else 'not started'; tot[st]=tot.get(st,0)+1
        rows.append(','.join(map(str,[i,j['rank'],j['set'],j['sec'],d,planned,s.get('K') or '',s.get('w',''),s.get('h',''),s.get('spp',''),f('build_s'),f('key_s'),f('air_s'),sum(x['wall_s'] for x in r),s.get('tar_mb',''),st])))
    open(OUT+'/timing.csv','w').write('\n'.join(rows)+'\n'); REP['totals']=tot; REP['output_gb']=round(folder_size()/1e9,2); REP['ended_utc']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()); report()
    open(OUT+'/SUMMARY.txt','w').write(f"level {REP.get('rule',{}).get('level')}\nshots {tot}\noutput {REP['output_gb']} GB\nhours {REP['elapsed_h']}\nspeed {json.dumps(REP.get('rule',{}).get('speed'))}\nfailed {REP['failed']}\n"); say('END',tot,REP['output_gb'],'GB')
if __name__=='__main__':
    def late(): time.sleep(max(1,END-MARGIN*.06-time.time())); say('HARD STOP'); [p.kill() for p in list(PROCS)]; report(); os._exit(0)
    threading.Thread(target=late,daemon=True).start()
    try: main()
    except BaseException as e: say('STOPPED WITH AN ERROR:',traceback.format_exc()[-3000:]); REP['error']=repr(e)[:400]
    finally:
        try: finish()
        except Exception: say(traceback.format_exc()[-2000:]); report()
    os._exit(1 if REP.get('error') else 0)

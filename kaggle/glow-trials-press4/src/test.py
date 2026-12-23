"""Sample test for water, one press, about 2 hours. The same ship shot and the same frames as the speed test (press 3:
every 2nd frame, 1, 3, ... 189, 1920x1080, 64 samples), drawn again at 320 samples. The two are then shown blind to
reviewers outside Kaggle: if 320 does not clearly win, the films use 64 (5 times cheaper). Saves every frame as it goes;
never starts a frame after AIM_H; makes h2-raw.mp4 (12 fps) from what exists. usage: test.py T0 OUT [small]"""
import glob, json, os, shutil, subprocess, sys, time, threading, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor, wait as fwait
T0=float(sys.argv[1]); OUT=sys.argv[2]; SMALL='small' in sys.argv; H=3600; PY=sys.executable
AIM=float(os.environ.get('AIM_H',1.0))*H; STOP=float(os.environ.get('STOP_H',1.4))*H
W_,H_,SPP=(1920,1080,int(os.environ.get('SPP',320))) if not SMALL else (320,180,4)
LAST=189 if not SMALL else 9; C2=list(range(1,LAST+1,2)); C4=list(range(1,LAST+1,4))
os.makedirs(OUT,exist_ok=True); L=open(OUT+'/log.txt','a'); R={'aim_h':AIM/H,'stop_h':STOP/H,'small':SMALL,'samples':SPP}
def say(*a):
    s='[%5.2f h] '%((time.time()-T0)/H)+' '.join(map(str,a)); print(s,flush=True); L.write(s+'\n'); L.flush()
def note(**k):
    R.update(k); json.dump(R,open(OUT+'/report.json.t','w'),indent=1); os.replace(OUT+'/report.json.t',OUT+'/report.json')
def left(): return T0+STOP-time.time()
def sh(c,t=None):
    try: p=subprocess.run(c,shell=True,capture_output=True,text=True,timeout=t); return p.returncode,(p.stdout+p.stderr)[-2000:]
    except subprocess.TimeoutExpired: return 124,'timed out'
FF=shutil.which('ffmpeg')
if not FF: import imageio_ffmpeg; FF=imageio_ffmpeg.get_ffmpeg_exe()

# 1. the shot's data (same code as ship-dusk)
t=time.time(); P=[(n,subprocess.Popen([PY,'-W','ignore',n],stdout=open(n+'.log','w'),stderr=subprocess.STDOUT)) for n in('motion.py','sailsim.py','bakesky.py')]
for n,p in P:
    if p.wait(): say(n,'FAILED',open(n+'.log').read()[-2000:]); note(result='setup failed'); raise SystemExit(1)
c,o=sh(f'{PY} -W ignore sea.py')
if c or not os.path.exists('foam/0192.npz'): say('sea.py FAILED',o); note(result='setup failed'); raise SystemExit(1)
say('shot data ready',round(time.time()-t),'s'); note(setup_s=round(time.time()-t))
g=[x for x in sh('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader')[1].split('\n') if 'MiB' in x]; say('cards',g); note(cards=g)
cards=list(range(len(g))) or [0]

def finish(src,png):
    """grade one linear EXR the way ship-dusk does"""
    c,o=sh(f'{PY} -W ignore -c "import post,sys; post.save(post.finish(post.load(sys.argv[1],.5),int(sys.argv[3])),sys.argv[2],\'AgX - Medium High Contrast\',\'16\')" {src} {png} {os.path.basename(png)[:4]}',600)
    if c or not os.path.exists(png): say('finish failed',src,o[-400:]); return False
    os.remove(src); return True

def render(tag,frames,args,runner,each_card=True):
    """frames shared out over the cards through a job file, coarsest first; returns {frame: seconds}"""
    D=f'jobs_{tag}'; shutil.rmtree(D,ignore_errors=True); os.makedirs(D); os.makedirs(f'{OUT}/{tag}',exist_ok=True)
    order=[]
    for s in(8,4,2,1): order+=[f for f in frames if f not in order and (frames.index(f)%s==0)]
    open(D+'/jobs','w').write(''.join(f'{i:04d}_{f} {f} {SPP}\n' for i,f in enumerate(order))); open(D+'/closed','w').close()
    procs={}
    for k in (cards if each_card else [0]):
        procs[k]=subprocess.Popen(runner+['x',str(W_),str(H_),str(SPP),'1','serve='+D,'deadline=%f'%(T0+AIM),'gpu=%d'%k]+args,stdout=open(f'{OUT}/{tag}-card{k}.txt','a'),stderr=subprocess.STDOUT)
    got={}; said=time.time(); pool=ThreadPoolExecutor(3); futs=[]      # grading runs on the CPU beside the cards
    while True:
        for m in sorted(glob.glob(D+'/*.done')):
            j=json.load(open(m)); f=j['frame']
            if f in got: continue
            src=next(iter(glob.glob(f"{D}/{j['id']}.exr")),None)
            got[f]=round(j['set']+j['render'],1)
            if src: futs.append(pool.submit(finish,src,f'{OUT}/{tag}/{f:04d}.png'))
        alive=any(p.poll() is None for p in procs.values())
        if not alive and len(got)>=len(glob.glob(D+'/*.done')): break
        if time.time()-said>600: said=time.time(); say(tag,len(got),'of',len(order),'frames')
        time.sleep(2)
    fwait(futs,timeout=max(60,left())); pool.shutdown(wait=False,cancel_futures=True)
    codes={k:p.returncode for k,p in procs.items()}
    if any(codes.values()): say(tag,'card exit codes',codes,open(f'{OUT}/{tag}-card{cards[0]}.txt').read()[-1500:])
    return got

def film(tag,frames,fps,name,vf=None):
    have=[f for f in frames if os.path.exists(f'{OUT}/{tag}/{f:04d}.png')]
    if len(have)<2: say(name,'not made: only',len(have),'frames'); return
    S=f'seq_{name}'; shutil.rmtree(S,ignore_errors=True); os.makedirs(S)
    for i,f in enumerate(have): os.symlink(os.path.abspath(f'{OUT}/{tag}/{f:04d}.png'),f'{S}/{i:05d}.png')
    c,o=sh(f'"{FF}" -y -v error -framerate {fps} -i {S}/%05d.png '+(f'-vf "{vf}" ' if vf else '')+f'-c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -movflags +faststart {OUT}/{name}.mp4',1800)
    say('film',name,'from',len(have),'frames','ok' if not c else 'FAILED '+o[-400:])

# 2. Cycles at the high sample count on the same frames as press 3 (every 4th first); find the working card setting first
dev=None
for o in ([['dev=OPTIX','dngpu=1'],['dev=OPTIX','dngpu=0'],['dev=CUDA','dngpu=0']] if g else [[]]):
    [os.remove(p) for p in glob.glob('probe_*')]; t=time.time(); c,x=sh(f'{PY} -W ignore scene.py probe 320 180 4 96 exr=2 gpu=0 '+' '.join(o),900); ok=c==0 and os.path.exists('probe_0096.exr'); say('cycles try',o,'ok' if ok else 'FAILED '+x[-600:],round(time.time()-t),'s')
    if ok: dev=o; break
if dev is None: say('Cycles could not render on the cards'); dev=[]
t=time.time(); fr=render('h',C2,['exr=2']+dev,[PY,'-W','ignore','scene.py'])
note(cycles=dict(frames=len(fr),of=len(C2),samples=SPP,wall_min=round((time.time()-t)/60,1),frame_s=fr))
say('cycles done',len(fr),'of',len(C2),'frames in',round((time.time()-t)/60,1),'min')
film('h',C2,12,'h2-raw')
say('all done',round((time.time()-T0)/H,2),'h')

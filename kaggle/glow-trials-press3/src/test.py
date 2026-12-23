"""Speed test for moving shots, one press, about an hour. Same ship shot as ship-dusk (sea, sail, crew: the hardest case for
in-betweens), rendered on every 2nd frame (1, 3, ... 189) with Cycles at 64 samples on both cards, every 4th frame first. From it:
  c4-minterp.mp4  every 4th frame + ffmpeg in-betweens
  c4-rife.mp4     every 4th frame + RIFE in-betweens
  c2-rife.mp4     every 2nd frame + RIFE in-betweens
  c2-raw.mp4      every 2nd frame shown at 12 fps (reference for the in-betweens)
Each is set against the 320-sample every-frame version from press 2 afterwards (not re-rendered here); rife_check/ holds
in-between frames for that. Saves every frame as it goes; never starts a frame after AIM_H; films are made from what exists.
usage: test.py T0 OUT [small]"""
import glob, json, os, shutil, subprocess, sys, time, threading, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor, wait as fwait
T0=float(sys.argv[1]); OUT=sys.argv[2]; SMALL='small' in sys.argv; H=3600; PY=sys.executable
AIM=float(os.environ.get('AIM_H',1.0))*H; STOP=float(os.environ.get('STOP_H',1.4))*H
W_,H_,SPP=(1920,1080,64) if not SMALL else (320,180,4)
LAST=189 if not SMALL else 9; C2=list(range(1,LAST+1,2)); C4=list(range(1,LAST+1,4))
os.makedirs(OUT,exist_ok=True); L=open(OUT+'/log.txt','a'); R={'aim_h':AIM/H,'stop_h':STOP/H,'small':SMALL}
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

# 2. Cycles on every 2nd frame (every 4th first); find the working card setting first
dev=None
for o in ([['dev=OPTIX','dngpu=1'],['dev=OPTIX','dngpu=0'],['dev=CUDA','dngpu=0']] if g else [[]]):
    [os.remove(p) for p in glob.glob('probe_*')]; t=time.time(); c,x=sh(f'{PY} -W ignore scene.py probe 320 180 4 96 exr=2 gpu=0 '+' '.join(o),900); ok=c==0 and os.path.exists('probe_0096.exr'); say('cycles try',o,'ok' if ok else 'FAILED '+x[-600:],round(time.time()-t),'s')
    if ok: dev=o; break
if dev is None: say('Cycles could not render on the cards'); dev=[]
t=time.time(); fr=render('c',C2,['exr=2']+dev,[PY,'-W','ignore','scene.py'])
note(cycles=dict(frames=len(fr),of=len(C2),samples=SPP,wall_min=round((time.time()-t)/60,1),frame_s=fr))
say('cycles done',len(fr),'of',len(C2),'frames in',round((time.time()-t)/60,1),'min')

# 3. in-betweens
film('c',C4,6,'c4-raw'); film('c',C2,12,'c2-raw')
film('c',C4,6,'c4-minterp','minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1')
def rife(step,name):
    t=time.time()
    try:
        if not os.path.exists('rife'):
            urllib.request.urlretrieve('https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-ncnn-vulkan-20221029-ubuntu.zip','rife.zip'); zipfile.ZipFile('rife.zip').extractall('rife')
        exe=glob.glob('rife/*/rife-ncnn-vulkan')[0]; os.chmod(exe,0o755); base=os.path.dirname(exe)
        if not glob.glob('/usr/share/vulkan/icd.d/nvidia*') and not glob.glob('/etc/vulkan/icd.d/nvidia*'):
            try: os.makedirs('/etc/vulkan/icd.d',exist_ok=True); json.dump({'file_format_version':'1.0.0','ICD':{'library_path':'libGLX_nvidia.so.0','api_version':'1.3'}},open('/etc/vulkan/icd.d/nvidia_icd.json','w'))
            except Exception as e: say('no vulkan list for the card',repr(e)[:200])
        I=f'rin_{name}'; O_=f'rout_{name}'; shutil.rmtree(I,ignore_errors=True); shutil.rmtree(O_,ignore_errors=True); os.makedirs(I); os.makedirs(O_)
        src=C4 if step==4 else C2; have=[f for f in src if os.path.exists(f'{OUT}/c/{f:04d}.png')]
        if len(have)<len(src): say(name,'has',len(have),'of',len(src),'frames; in-betweens use what is there')
        for i,f in enumerate(have): shutil.copy(f'{OUT}/c/{f:04d}.png',f'{I}/{i:05d}.png')
        n=(len(have)-1)*step+1; how='none'
        for gpu in ('0','-1'):
            if left()<120: break
            c,o=sh(f'{exe} -i {I} -o {O_} -n {n} -m {base}/rife-v4.6 -g {gpu} -f %05d.png',max(60,int(left())-60))
            say(name,'rife on','card' if gpu=='0' else 'CPU','ok' if c==0 else 'FAILED '+o[-300:])
            if c==0 and len(glob.glob(O_+'/*.png'))>=n-1: how='card' if gpu=='0' else 'CPU'; break
        outs=sorted(glob.glob(O_+'/*.png'))
        if len(outs)>1:
            S=f'seq_{name}'; shutil.rmtree(S,ignore_errors=True); os.makedirs(S)
            for i,p in enumerate(outs): os.symlink(os.path.abspath(p),f'{S}/{i:05d}.png')
            os.makedirs(f'{OUT}/rife_check',exist_ok=True)
            for k in (2,50,98,146):                    # frames 3, 51, 99, 147: made-up frames in both, real in press 2
                if k<len(outs): shutil.copy(outs[k],f'{OUT}/rife_check/{name}_{k+1:04d}.png')
            c,o=sh(f'"{FF}" -y -v error -framerate 24 -i {S}/%05d.png -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -movflags +faststart {OUT}/{name}.mp4',1800)
            say('film',name,'from',len(outs),'frames','ok' if not c else 'FAILED '+o[-300:])
        note(**{name:dict(on=how,frames_in=len(have),minutes=round((time.time()-t)/60,1))})
    except Exception as e: say(name,'failed',repr(e)[:400]); note(**{name:repr(e)[:400]})
rife(4,'c4-rife'); rife(2,'c2-rife')
note(result='done',total_hours=round((time.time()-T0)/H,2)); say('all done',R['total_hours'],'h')

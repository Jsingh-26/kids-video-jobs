"""One press, one shot. Prepare the scene, time a few real frames on both cards, pick the most samples that fit the hours, render
all 192 frames, finish them and make the film. Everything is saved as it goes; if time runs out, the frames that are missing are
the in-between ones, and the film is still made.
usage: final.py T0 OUT [small]"""
import glob, json, os, shutil, subprocess, sys, time
T0=float(sys.argv[1]); OUT=sys.argv[2]; SMALL='small' in sys.argv; H=3600; NF=192; PY=sys.executable
AIM=float(os.environ.get('AIM_H',4.0))*H; STOP=float(os.environ.get('STOP_H',5.0))*H; STEP=int(os.environ.get('STEP',1)); FRAMES=list(range(1,NF+1)) if STEP==1 else list(range(1,NF+2,STEP)); NR=len(FRAMES)      # STEP 2: draw every second frame and one past the end, fill the gaps afterwards
ENDS=9*60      # finish by AIM; never start a frame after STOP
W_,H_,LO,HI,TEST=(1920,1080,64,320,(64,320)) if not SMALL else (320,180,2,6,(2,6))
D='jobs'; os.makedirs(OUT,exist_ok=True); shutil.rmtree(D,ignore_errors=True); os.makedirs(D); L=open(OUT+'/log.txt','a'); R={'aim_h':AIM/H,'stop_h':STOP/H}
def say(*a): s='[%5.2f h] '%((time.time()-T0)/H)+' '.join(map(str,a)); print(s,flush=True); L.write(s+'\n'); L.flush()
def note(**k): R.update(k); json.dump(R,open(OUT+'/run.json.t','w'),indent=1); os.replace(OUT+'/run.json.t',OUT+'/run.json')
def run(n,made):
    t=time.time(); p=subprocess.run([PY,'-W','ignore',n],capture_output=True,text=True)
    if p.returncode or not os.path.exists(made): say(n,'FAILED',(p.stdout+p.stderr)[-2500:]); raise SystemExit(1)
    say(n,round(time.time()-t),'s'); return round(time.time()-t)
if not os.path.exists('foam/0192.npz'):
    # cloth and sky can run beside the ship's motion; foam needs the motion
    t=time.time(); P=[(n,subprocess.Popen([PY,'-W','ignore',n],stdout=open(n+'.log','w'),stderr=subprocess.STDOUT)) for n in('motion.py','sailsim.py','bakesky.py')]
    for n,p in P:
        if p.wait(): say(n,'FAILED',open(n+'.log').read()[-2500:]); raise SystemExit(1)
    for m in('motion.npz','sail.npy','sky_bake.exr'):
        if not os.path.exists(m): say(m,'was not made'); raise SystemExit(1)
    say('motion, cloth and sky',round(time.time()-t),'s'); run('sea.py','foam/0192.npz')
g=subprocess.run('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader',shell=True,capture_output=True,text=True).stdout.split('\n'); g=[x for x in g if x.strip()]; say('cards',g)
# which way of using the card works here; each try is one tiny frame
dev=None
for o in ([] if SMALL and not g else [['dev=OPTIX','dngpu=1'],['dev=OPTIX','dngpu=0'],['dev=CUDA','dngpu=0']]):
    t=time.time(); p=subprocess.run([PY,'-W','ignore','scene.py','probe','320','180','4','96','exr=2','gpu=0']+o,capture_output=True,text=True); ok=p.returncode==0 and os.path.exists('probe_0096.exr'); say('try',o,'ok' if ok else 'FAILED '+(p.stdout+p.stderr)[-1200:],round(time.time()-t),'s')
    if ok: dev=o; break
if dev is None:
    if not SMALL: say('no card could render, stopping so no hours are wasted'); note(result='no working card'); raise SystemExit(1)
    dev=[]
cards=range(len(g)) if g else range(1 if not SMALL else 2); note(cards=g,device=dev)
def start(k): return subprocess.Popen([PY,'-W','ignore','scene.py','x',str(W_),str(H_),str(LO),'1-193','exr=2','serve='+D,'deadline=%f'%(T0+STOP),'gpu=%d'%k]+dev,stdout=open(f'{OUT}/card{k}.txt','a'),stderr=subprocess.STDOUT)
jobs=[]; ids={}
def add(f,n):
    i='%04d_%d'%(len(jobs),f); jobs.append(f'{i} {f} {n}\n'); ids[i]=f; open(D+'/jobs.t','w').write(''.join(jobs)); os.replace(D+'/jobs.t',D+'/jobs')
def done(): return {os.path.basename(p)[:-5]:json.load(open(p)) for p in glob.glob(D+'/*.done')}
n=len(cards); warm=[1,97][:n]; mid=[41,137][:n]
for f in warm: add(f,TEST[0])           # the first frame on a card also loads its programs: not counted
for f in mid: add(f,TEST[0])
for f in warm: add(f,TEST[1])
W={k:[start(k),0] for k in cards}
fin=subprocess.Popen([PY,'-W','ignore','finish.py',D,OUT,D+'/spp'],stdout=open(OUT+'/finish.txt','w'),stderr=subprocess.STDOUT)
def tend():
    """restart a card's program if it fell over, up to three times, and give its frame back"""
    for k,w in W.items():
        c=w[0].poll()
        if c not in(None,0) and w[1]<3 and time.time()<T0+STOP:
            w[1]+=1; say('card',k,'stopped with code',c,'- starting again',open(f'{OUT}/card{k}.txt').read()[-600:])
            for p in glob.glob(D+'/*.claim'):
                if open(p).read()==str(k) and not os.path.exists(p[:-6]+'.done'): os.remove(p)
            w[0]=start(k)
    return any(w[0].poll() is None for w in W.values())
def wait(m):
    said=0
    while len(done())<m and tend():
        time.sleep(2)
        if time.time()-said>600: said=time.time(); say(len(done()),'of',len(jobs),'frames done')
wait(len(jobs)); J=done(); note(timing=sorted(J.values(),key=lambda j:j['id'])); say('timing',R['timing'])
if len(J)<len(jobs): say('timing frames did not finish'); [w[0].kill() for w in W.values()]; fin.kill(); note(result='timing failed'); raise SystemExit(1)
c=lambda j:j['set']+j['render']; a=[c(j) for i,j in J.items() if n<=int(i[:4])<2*n]; b=[c(j) for i,j in J.items() if int(i[:4])>=2*n]; a,b=sum(a)/n,sum(b)/n
per=max((b-a)/(TEST[1]-TEST[0]),1e-3); fixed=max(a-per*TEST[0],0); each=(T0+AIM-ENDS-time.time())*n/NR*.95; spp=int((each-fixed)/per); step=16 if not SMALL else 1; spp=max(LO,min(HI,spp//step*step)); need=(fixed+per*spp)*NR/n
say(f'{fixed:.0f} s a frame plus {per:.3f} s a sample; {spp} samples, about {need/H:.2f} h for {NR} frames on {n} card(s)'); note(samples=spp,seconds_fixed=round(fixed,1),seconds_per_sample=round(per,3),render_hours_expected=round(need/H,2))
open(D+'/spp.t','w').write(str(spp)); os.replace(D+'/spp.t',D+'/spp')
have={j['frame'] for j in J.values() if j['spp']==spp}; order=[]       # coarse to fine: every 8th, 4th, 2nd, then the rest
for s in(8,4,2,1): order+=[f for f in FRAMES if (f-1)%s==0 and f not in order]
if STEP==1 and NF not in order[:25]: order.remove(NF); order.insert(24,NF)
if SMALL: order=order[:int(os.environ.get('SMALL_N',24))]
for f in order:
    if f not in have: add(f,spp)
open(D+'/closed','w').close(); wait(len(jobs)); open(D+'/finish_end','w').close(); fin.wait(1200)
got=sorted(int(os.path.basename(p)[:4]) for p in glob.glob(OUT+'/frames/*.png')); say(len(got),'frames finished'); note(frames_done=len(got),render_hours=round((time.time()-T0)/H,2))
ff=shutil.which('ffmpeg')
if not ff: import imageio_ffmpeg; ff=imageio_ffmpeg.get_ffmpeg_exe()
step=next((s for s in(1,2,4,8) if set(f for f in FRAMES if (f-1)%s==0)<=set(got) and s>=STEP),None)
if step and ff:
    os.makedirs('seq',exist_ok=True); [os.remove(p) for p in glob.glob('seq/*')]; fr=[f for f in FRAMES if (f-1)%step==0]+([NF] if STEP==1 and step>1 and NF in got else [])
    for i,f in enumerate(fr): os.symlink(os.path.abspath(f'{OUT}/frames/{f:04d}.png'),f'seq/{i:04d}.png')
    mv=[] if step==1 else ['-vf','tpad=stop_mode=clone:stop=3,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1','-frames:v',str(NF)]; p=subprocess.run([ff,'-y','-v','error','-framerate',f'{24/step}','-i','seq/%04d.png']+mv+['-c:v','libx264','-preset','slow','-crf','12','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',OUT+'/ship-dusk.mp4'],capture_output=True,text=True); say('film made from every',step,'frame(s)',p.stderr[-600:])
note(result='whole shot' if len(got)==NR else f'{len(got)} of {NR} frames',film_from_every=step,total_hours=round((time.time()-T0)/H,2)); say(R['result'],R['total_hours'],'h')

import numpy as np, soundfile as sf, subprocess, re
from scipy.signal import butter, sosfilt, resample_poly
SR=48000; D=20.0; N=int(SR*D); rng=np.random.default_rng(3); bed=np.zeros((N,2)); vo=np.zeros(N); T=np.arange(N)/SR
def add(b,t,x,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,N-i)]; b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.2; b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.2
def bell(f,d=1.6,b=1): n=int(d*SR); t=np.arange(n)/SR; return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k/d) for r,a,k in[(1,1,4),(2.0,.35,6),(2.76,.32*b,8),(5.4,.12*b,14)])*np.minimum(1,t/.006)
def pluck(f,d=2.2):
    n=int(SR/f); y=np.zeros(int(d*SR)); y[:n]=np.convolve(rng.uniform(-1,1,n),np.ones(6)/6,'same')
    for i in range(n+1,len(y)): y[i]=.4985*(y[i-n]+y[i-n-1])
    return y*np.minimum(1,np.arange(len(y))/200)
def noise(d,lo,hi,a=.2): n=int(d*SR); x=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.normal(0,1,n)); t=np.linspace(0,1,n); return x*np.minimum(1,t/a)*(1-t)**1.6
starts={'l1':.30,'l2':3.72,'l3':7.35,'l4':11.0}
for k,t in starts.items():
    a,sr=sf.read(f'voice/{k}.wav'); a=resample_poly(a,2,1); i=int(t*SR); vo[i:i+len(a)]+=a
a,sr=sf.read('voice/l5.wav'); cut=int(1.46*sr); A=resample_poly(a[:cut],2,1); B=resample_poly(a[cut:],2,1)
A[-480:]*=np.linspace(1,0,480); B[:240]*=np.linspace(0,1,240)
for x,t in((A,14.15),(B,16.10)): i=int(t*SR); vo[i:i+len(x)]+=x
vo*=.16/np.sqrt(np.mean(vo[np.abs(vo)>.01]**2))
hz=lambda m:440*2**((m-69)/12)
dr=np.zeros(N)
for m,g in((38,.5),(45,.34),(50,.16),(57,.07)):
    for det in(-.12,.13): dr+=g*np.sin(2*np.pi*(hz(m)+det)*T+det*9)
env=np.interp(T,[0,1.0,16.0,16.6,17.2,20],[0,1,1,.75,.45,.6])*(1+.12*np.sin(2*np.pi*.21*T)); 
for c in(0,1): bed[:,c]+=dr*env*.050
for t,m in((1.0,62),(2.4,69),(3.7,65),(4.6,67),(5.5,69),(6.5,62),(7.4,57),(9.0,69),(9.6,72),(10.2,74),(11.0,62),(11.45,69),(11.9,72),(12.35,74),(12.8,69),(13.3,65),(14.1,62),(15.0,60)): add(bed,t,pluck(hz(m)),.16,((m*7)%5-2)/5)
add(bed,1.18,bell(hz(74)),.085,-.2); add(bed,1.42,bell(hz(81)),.045,.2)
for t,m in((8.45,69),(8.75,74),(9.05,78),(9.35,81),(9.7,86)): add(bed,t,bell(hz(m)),.055,(t-9)/2)
add(bed,5.4,bell(hz(62),2.4,.4),.07)
for m,g in((50,.12),(51,.085),(57,.06)): add(bed,16.12,bell(hz(m),3.4,.7),g)
add(bed,18.2,bell(hz(38),2.6,.3),.12); add(bed,18.5,bell(hz(50),1.6,.5),.09); add(bed,18.72,bell(hz(51),1.8,.5),.10)
for t,d,g in((.62,.5,.05),(3.3,.35,.06),(6.85,.4,.05),(10.7,.35,.05),(13.8,.35,.05),(18.05,.3,.05)): add(bed,t,noise(d,300,2600,.45),g)
for t in(.08,11.9,12.35): add(bed,t,noise(.35,2500,7000,.1),.02)
sn=noise(.07,900,6000,.02); add(bed,7.92,sn,.30); add(bed,7.955,sn[::2],.14)
add(bed,11.38,noise(.25,60,220,.03),.30)
# duck, level, master
e=np.abs(vo); k=int(.12*SR); e=np.convolve(e,np.ones(k)/k,'same'); duck=1-.42*np.clip(e/.06,0,1); m=bed*duck[:,None]+vo[:,None]
m[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]; m[:2400]*=np.linspace(0,1,2400)[:,None]
sf.write('out/raw.wav',m/max(1,np.abs(m).max()/.9),SR); sf.write('out/vo.wav',vo,SR); sf.write('out/bed.wav',bed*duck[:,None],SR)
r=subprocess.run('ffmpeg -hide_banner -i out/raw.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -',shell=True,capture_output=True,text=True).stderr
g=lambda k:re.search(f'"{k}" : "(-?[\\d.]+)"',r)[1]
subprocess.run(f"ffmpeg -v error -y -i out/raw.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={g('input_i')}:measured_TP={g('input_tp')}:measured_LRA={g('input_lra')}:measured_thresh={g('input_thresh')}:linear=true -ar 48000 out/mix.wav",shell=True,check=True)
print('voice over bed dB',round(20*np.log10(np.sqrt(np.mean(vo[e>.03]**2))/np.sqrt(np.mean((bed*duck[:,None])[e>.03]**2))),1))

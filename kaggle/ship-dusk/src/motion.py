"""Ship heave/pitch/roll/yaw from the water under the hull, smoothed like 20+ tons; and the camera operator."""
import numpy as np, math
from cfg import *; import ocean
def ship_motion():
    import os
    if os.path.exists('motion.npz'): return dict(np.load('motion.npz'))
    dt=1/FPS; n0=int(14*FPS); n=n0+NF+30; s=np.linspace(-6,6,13); b=np.linspace(-1.8,1.8,5); S,B=np.meshgrid(s,b,indexing='ij'); 
    X=SHIP0[0]+S*FWD[0]+B*PORT[0]; Y=SHIP0[1]+S*FWD[1]+B*PORT[1]; A=np.stack([np.ones(S.size),S.ravel(),B.ravel()],1); Pi=np.linalg.pinv(A)
    tar=np.array([Pi@ocean.height_only(t_of(1)+(i-n0)*dt,X,Y,which=(0,1,2)).ravel() for i in range(n)])
    x=np.zeros(3); v=np.zeros(3); w=np.array([2.1,2.0,1.55]); z=np.array([.55,.55,.22]); out=[]   # natural freq (rad/s), damping: heave, pitch, roll
    gain=np.array([1.,.95,1.5])
    for i in range(n):
        for _ in range(4): a=w*w*(tar[i]*gain-x)-2*z*w*v; v=v+a*dt/4; x=x+v*dt/4
        out.append(x.copy())
    o=np.array(out)[n0-1:]           # index f (1-based) -> o[f]
    f=np.arange(len(o)); yaw=.012*np.sin(f/FPS*.8+.4)+.004*np.sin(f/FPS*1.9)
    return dict(heave=o[:,0],pitch=np.arctan(o[:,1]),roll=np.arctan(o[:,2]),yaw=yaw)
def smooth_noise(seed,f,scale):
    r=np.random.default_rng(seed).normal(size=64); x=np.asarray(f)/FPS/scale+3; i=np.floor(x).astype(int); a=x-i; a=a*a*(3-2*a); return r[i]*(1-a)+r[i+1]*a
def camera(f):
    f=np.asarray(f,float); u=np.clip((f-1)/(NF-1),-.2,1.2); t=(f-1)/FPS
    e=u*u*(3-2*u)*.35+u*.65
    x=-1.35+2.9*e+.05*smooth_noise(1,f,1.7); y=0+.5*e; z=CAMH+.10*np.sin(t*1.25+.6)+.05*np.sin(t*2.1)+.03*smooth_noise(2,f,.9)
    # operator re-frames a little late: look target follows ship with lag
    lag=.45; ul=np.clip(u-lag/8,-.2,1.2); el=ul*ul*(3-2*ul)*.35+ul*.65
    tx=SHIP0[0]+.15+.62*(.5-el)*-1.0*0+.35*(el-.5); pan=np.arctan2(tx-x,DIST-y)+.0012*smooth_noise(3,f,.8)+.0005*smooth_noise(4,f,.25)
    tilt=math.radians(2.35)+.0010*smooth_noise(5,f,.9)+.0005*smooth_noise(6,f,.22)-.0006*np.sin(t*1.25+.6)
    roll=math.radians(.12)+.0014*np.sin(t*1.05)+.0008*smooth_noise(7,f,.7)
    return x,y,z,pan,tilt,roll
if __name__=='__main__':
    m=ship_motion(); 
    for k,a in m.items(): a=a[1:193]; print(k,np.round([a.min(),a.max()],3), 'deg' if k!='heave' else 'm', np.round(np.degrees([a.min(),a.max()]),2) if k!='heave' else '')
    np.savez('motion.npz',**m); x,y,z,p,ti,r=camera(np.arange(1,193)); print('cam x',x[0],x[-1],'pan',np.degrees(p[[0,95,-1]]))
    edge=lambda f:np.degrees(np.arctan2(SHIP0[0]+4.6-camera(f)[0],DIST)); print('sail edge az at 0,3,5,8s',[round(float(edge(k)),2) for k in (1,73,121,192)],'sun',np.degrees(SUN_AZ))

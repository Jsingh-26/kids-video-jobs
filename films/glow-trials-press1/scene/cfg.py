"""Shared numbers. Frame of reference moves with the ship: camera near origin looking +Y, water streams past."""
import numpy as np, math
FPS=24; NF=192; W,H=1920,1080
LENS=85.; SENSOR=36.; CAMH=1.5; DIST=50.
HEAD=math.radians(180+38)            # heading angle from +X: bow to screen-left and toward camera
FWD=np.array([math.cos(HEAD),math.sin(HEAD)]); PORT=np.array([-FWD[1],FWD[0]])
SPEED=2.3; V=FWD*SPEED
SHIP0=np.array([0.9,DIST])
import os
SUN_EL=math.radians(float(os.environ.get('GLOW_SUN_EL','3.5'))); SUN_AZ=math.radians(float(os.environ.get('GLOW_SUN_AZ','5.35')))   # azimuth to the right of +Y; env overrides for time-of-day plates
SKY_FILE=os.environ.get('GLOW_SKY','sky_bake.exr')   # baked sky made by bakesky.py for this sun
def sun_light(el_deg=None):
    """Sun lamp energy, colour and disc colour for a sun elevation (degrees). 3.5 gives the original dusk numbers exactly;
    the others are hand-set guesses (redder and dimmer near the horizon, whiter higher up, off below it)."""
    el=math.degrees(SUN_EL) if el_deg is None else el_deg
    E=[(-2.,0.,(1.,.40,.12)),(0.,1.5,(1.,.40,.12)),(1.5,5.,(1.,.45,.15)),(3.5,7.,(1.,.52,.20)),(8.,8.,(1.,.66,.38)),(15.,8.,(1.,.80,.58)),(40.,8.,(1.,.93,.84))]
    el=min(max(el,E[0][0]),E[-1][0])
    for (a,ea,ca),(b,eb,cb) in zip(E,E[1:]):
        if a<=el<=b: k=(el-a)/(b-a) if b>a else 0; e=ea+(eb-ea)*k; c=tuple(x+(y-x)*k for x,y in zip(ca,cb)); break
    return e,c,(1500.*c[0],690./.52*c[1],215./.20*c[2])   # disc emission: (1500,690,215) at the original colour
SUN=np.array([math.sin(SUN_AZ)*math.cos(SUN_EL),math.cos(SUN_AZ)*math.cos(SUN_EL),math.sin(SUN_EL)])
WIND=math.radians(-112)              # waves/wind travel mostly toward camera and a little left
T0=20.                               # sim time at frame 1
def t_of(f): return T0+(f-1)/FPS

"""Shared numbers. Frame of reference moves with the ship: camera near origin looking +Y, water streams past."""
import numpy as np, math
FPS=24; NF=192; W,H=1920,1080
LENS=85.; SENSOR=36.; CAMH=1.5; DIST=50.
HEAD=math.radians(180+38)            # heading angle from +X: bow to screen-left and toward camera
FWD=np.array([math.cos(HEAD),math.sin(HEAD)]); PORT=np.array([-FWD[1],FWD[0]])
SPEED=2.3; V=FWD*SPEED
SHIP0=np.array([0.9,DIST])
SUN_EL=math.radians(3.5); SUN_AZ=math.radians(6.2)   # azimuth to the right of +Y
SUN=np.array([math.sin(SUN_AZ)*math.cos(SUN_EL),math.cos(SUN_AZ)*math.cos(SUN_EL),math.sin(SUN_EL)])
WIND=math.radians(-112)              # waves/wind travel mostly toward camera and a little left
T0=20.                               # sim time at frame 1
def t_of(f): return T0+(f-1)/FPS

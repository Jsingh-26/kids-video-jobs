"""Shared numbers for SKYSEA. Camera sits near the origin and looks along +Y (its own heading); the sun is placed by its angle to the right of the view."""
import numpy as np, math, os
HERE=os.path.dirname(os.path.abspath(__file__)); BAKED=os.path.join(HERE,'baked')
FPS=24; V=np.array([0.,0.]); WIND=math.radians(-112); T0=20.
def t_of(f): return T0+(f-1)/FPS
# el = sun height, az = degrees to the right of the view, sun = colour of direct light, ratio = direct/sky light on the ground, ev = exposure stops on top of auto
#           sea: multipliers for (wind sea, swell, medium, short, ripple, chop)
LIGHTS={
 'dawn':   dict(el=4.0, az=13, sun=(1.,.56,.28),ratio=.34,air=.9,aero=0.9,oz=2.0,key=.078,ev=0,sat=1.10,wb=(1,1,1),cl=.95,glint=(1.,.70,.40,1.15),sea='.50/.74/1.0/1.2/1.8/1.3',look='AgX - Medium High Contrast',haze=1.25),
 'morning':dict(el=49., az=58, sun=(1.,.93,.83),ratio=5.5,air=1.,aero=.5,oz=1.0,key=.70,ev=0,sat=1.22,wb=(.985,1,1.03),cl=1.15,sea='.55/.75/.95/1.1/1.2/1.3',look='AgX - Medium High Contrast',haze=1.),
 # the sea with the ship, mid-morning: sun ahead and to the right, so that the sail glows and the water glitters
 'seamorn':dict(el=36., az=27, sun=(1.,.90,.76),ratio=4.6,air=1.,aero=.65,oz=1.0,key=.60,ev=0,sat=1.16,wb=(1.0,1,1.0),cl=1.15,glint=(1.,.97,.90,2.6),sea='.55/.75/.95/1.1/1.2/1.3',look='AgX - Medium High Contrast',haze=1.15),
 'noon':   dict(el=75., az=25, sun=(1.,.96,.90),ratio=7.0,air=1.,aero=.45,oz=1.0,key=.66,ev=0,sat=1.25,wb=(.98,1,1.04),cl=.55,zen=(1.,(.42,.62,.86),.35),sea='.55/.70/.95/1.1/1.2/1.3',look='AgX - Medium High Contrast',haze=1.),
 'golden': dict(el=9.,  az=11, sun=(1.,.66,.36),ratio=1.2,air=1.,aero=0.75,oz=1.2,key=.088,ev=0,sat=1.25,wb=(1.0,1,1.04),cl=1.,zen=(.8,(.66,.88,1.10),0),blue=(.62,.92,1.30),sea='.58/.80/1.0/1.2/1.35/1.35',look='AgX - Medium High Contrast',haze=1.1),
 'dusk':   dict(el=-4., az=9,  sun=(1.,.4,.2),  ratio=0., air=1.,aero=1.2,oz=1.3,key=.050,ev=0,sat=.84,wb=(.98,1.03,.95),cl=.45,zen=(1.,(.52,.80,.94),0),blue=(.50,.95,.95),band=(1.35,1.5,1.4,.50,(1.25,.62,.36)),sea='.35/.55/.70/.80/.9/1.2',look='AgX - Medium High Contrast',haze=1.25),
 # the eruption morning: about 7:15, sun low enough to reach under the umbrella cloud
 'erupt':  dict(el=23., az=103,sun=(1.,.80,.56),ratio=3.7,air=1.,aero=.8,oz=1.0,key=.46,ev=0,sat=1.2,wb=(1.02,1,.98),cl=.35,sea='.55/.95/.95/1.0/1.1/1.3',look='AgX - Medium High Contrast',haze=1.),
 # late in the eruption, about 6 in the evening: the boat has drifted downwind (east of the island) and looks west under the spreading cloud; the sun is a dull copper disc in the ash
 'late':   dict(el=12.5,az=23, sun=(1.,.52,.24),ratio=.62,air=1.,aero=2.2,oz=.6,key=.150,ev=0,sat=1.0,wb=(1.03,1,.93),cl=0.,sea='.60/1.0/.95/1.0/1.0/1.3',look='AgX - Medium High Contrast',haze=2.4,murk=(.62,(.50,.395,.265),.45),disc=(1.,.36,.11,20.),amb=(1.95,1.72,1.36)),
 # Crete looking north, about 6:15 / 5:00
 'crmorn': dict(el=12., az=92, sun=(1.,.72,.44),ratio=1.7,air=1.,aero=.8,oz=1.0,key=.42,ev=0,sat=1.18,wb=(1.02,1,.98),cl=.45,sea='.30/.45/.7/.9/1.1/1.3',look='AgX - Medium High Contrast',haze=1.),
 'covedawn':dict(el=4.6, az=17, sun=(1.,.58,.30),ratio=.55,air=1.,aero=.9,oz=1.8,key=.105,ev=0,sat=1.10,wb=(1,1,1),cl=.85,glint=(1.,.74,.46,1.3),sea='.28/.45/.7/.95/1.5/1.25',look='AgX - Medium High Contrast',haze=1.25),
 'crdawn': dict(el=3.5, az=62, sun=(1.,.52,.24),ratio=.4,air=1.,aero=1.0,oz=2.0,key=.16,ev=0,sat=1.12,wb=(1,1,1),cl=.6,sea='.25/.40/.6/.8/1.0/1.2',look='AgX - Medium High Contrast',haze=1.2),
}
# lens mm, height, tilt up in degrees, column?
CAMS={
 'sea':   dict(lens=50,h=2.2,horizon=.36),
 'shore': dict(lens=32,h=1.75,horizon=.60,ev=.45),
 'cove':  dict(lens=30,h=1.6,horizon=.52,ev=.20),
 'pumice':dict(lens=30,h=.95,horizon=.74,col='ship30',ev=.25),
 'ship30':dict(lens=20,h=3.2,horizon=.17,col='ship30'),
 'crete': dict(lens=32,h=1.7,horizon=.36,col='crete'),
}
ALIAS={('sea','morning'):'seamorn',('cove','dawn'):'covedawn',('pumice','morning'):'erupt',('ship30','morning'):'erupt',('ship30','erupt'):'erupt',('ship30','late'):'late',('ship30','dusk'):'late',('crete','morning'):'crmorn',('crete','dawn'):'crdawn'}

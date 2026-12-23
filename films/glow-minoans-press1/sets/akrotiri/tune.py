LS={ # sun height, bearing, sun rgb, sun W, sky k, haze rgb, haze k, haze distance m, look, ev outside, ev inside
 'dawn':(4.5,64.,(1.,.52,.27),2.2,.12,(.50,.45,.40),1.,5000,'AgX - Medium High Contrast',1.2,1.9),
 'morning':(60.,110.,(1.,.92,.80),4.8,.042,(.46,.60,.70),1.,3000,'AgX - Medium High Contrast',.8,1.0),
 'noon':(76.,180.,(1.,.95,.87),5.0,.040,(.48,.62,.72),1.,2600,'AgX - Medium High Contrast',-.2,.5),
 'golden':(13.,287.,(1.,.54,.23),5.4,.060,(.50,.46,.40),1.,5000,'AgX - Medium High Contrast',1.1,1.9),
 'night':(38.,205.,(.55,.70,1.),.035,.35,(.018,.034,.072),1.,900,'AgX - Medium High Contrast',3.0,3.2),
 'ashdark':(40.,150.,(1.,.8,.55),.0,.42,(.36,.33,.265),.165,150,'AgX - Medium High Contrast',1.5,2.55)}
CLOUD={'night':(0.,0.,0.),'dawn':(4.5,3.6,3.0),'morning':(15.,16.,17.),'noon':(15.,16.,17.),'golden':(10.,8.,6.)}   # before sky k
SKYLOW={'golden':(1.75,1.0,.55),'dawn':(1.35,.86,.70)}; SKYHIGH={'golden':(.80,.90,1.05),'dawn':(.50,.66,1.15)}
SKYTINT={k:(1.,1.,1.) for k in CLOUD}
FILL={'dawn':(7.5,(.66,.80,1.)),'morning':(14.,(1.,.95,.86)),'noon':(15.,(1.,.96,.9)),'golden':(3.6,(1.,.88,.72)),'night':(1.5,(1.,.56,.27)),'ashdark':(3.2,(1.,.90,.74))}
PACKFILL=(4.2,(.76,.85,1.))
SHAFT={'packed':(.10,.34,3.2,.9,(1.7,2.1,5.35),(-.30,.2,4.2)),'window':(.85,.8,11.,.10,(-2.45,1.45,4.55),(.35,.45,3.95)),'sill':(.5,.45,3.6,.10,(-2.45,1.25,4.45),(-.2,.40,3.72))}   # w, h, watts, spread, from, to
ROOMSKY={'morning':26.}; LAMPW=1.1; FLAME=2.4; LEV={('square','morning'):.2,('window','noon'):.35}
SUN={'square':{'morning':(38.,120.,5.2)},'facade':{'morning':(36.,116.,5.2)},'street':{'golden':(20.,250.,4.8)},'sill':{'morning':(36.,190.,5.2)},'shelf':{'morning':(10.5,146.,9.)},'toiletlow':{'noon':(45.,234.,26.)},'toiletclose':{'noon':(45.,234.,26.)},'plaster':{'morning':(27.,248.,5.)},'window':{'morning':(52.,125.,4.8)},'room':{'morning':(25.,153.,5.5)},'toilet':{'noon':(45.,234.,26.),'morning':(50.,251.,20.)},'jars':{'morning':(43.,118.,20.)}}   # sun height, bearing, strength used for these rooms only
BLOOM={'night':.12}; SAT={('noon','clean'):.86,('morning','clean'):.95,('ashdark','pumice'):.55,('morning','pumice'):.62,('ashdark','packed'):.8}
CAMEV={'street':.5,'sill':.15,'room':.9,'toilet':.55,'toiletlow':.5,'toiletclose':.5,'plaster':.1,'shelf':-.55,'jars':1.35}
CAMS={ # position, target (None = level, facing), lens, f-stop, focus point, shift_y
 'window':((0.,2.50,4.60),(0.,-1.,4.60),22.,8.,(0,-1.5,4.2),-.100),
 'sill':((.565,1.595,4.092),(-.20,.32,3.725),70.,2.8,(-.33,.42,3.72),0.),
 'square':((3.05,-9.3,1.62),(-.95,0.,3.35),22.,7.1,(0,0,4),0.),
 'street':((1.55,-13.9,1.6),(2.35,-33.,.85),30.,3.5,(1.9,-23.,1),0.),
 'facade':((-1.55,-8.9,1.6),(1.05,0.,4.15),25.,8.,(0,0,4.2),0.),
 'room':((.72,.30,4.42),(-.55,5.2,3.86),23.,8.,(-.4,4.2,4.),0.),
 'shelf':((-1.30,1.75,4.52),(-2.46,2.95,4.14),50.,4.,(-2.47,2.92,4.15),0.),
 'toilet':((.13,-.42,1.42),(-.01,1.62,.50),22.,5.6,(0,1.4,.4),0.),
 'toiletclose':((.05,.42,1.12),(-.005,1.60,.12),32.,5.6,(0,1.5,.35),0.),
 'toiletlow':((.26,.30,.72),(-.03,1.62,.27),26.,5.6,(0,1.5,.3),0.),
 'plaster':((-.21,-.46,.20),(.045,0.,.262),50.,4.,(.02,0.,.26),0.),
 'jars':((.30,-.60,1.86),(-.10,3.2,.52),25.,5.6,(0,1.7,.9),0.)}

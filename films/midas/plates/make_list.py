"""The film's lifelike plates -> plates.json. Order = priority. Two plates of one shot (a, b) share set, camera, seed and size.
usage: python make_list.py   (ids: set-camera-state)"""
import json, os
G,O,K,R='gold gordion knot river'.split()
L=[  # set, camera, state name, options
(G,'loaf','g0','gild=0'),(G,'loaf','g1','gild=1'),(G,'loaf','lit','clothlit=1'),(G,'clothmacro','shade','ev=.4'),(G,'clothmacro','lit','clothlit=1'),
(O,'cloth','dark','state=a'),(O,'cloth','lamp','state=b'),(O,'weave','l','key=-.6'),(O,'weave','m','key=0'),(O,'weave','r','key=.6'),
(G,'cap','g0','gild=0'),(G,'cap','g1','gild=1'),(G,'cap','evening','time=evening'),
(O,'mound','dawn','state=dawn'),(O,'mound','dusk','state=dusk'),(O,'mound','afternoon','state=afternoon'),
(O,'room','1957','era=1957'),(O,'room','lamps','era=1957 lamps=1'),(O,'room','ancient','era=ancient'),(O,'plan','a',''),(O,'lampin','a',''),
(R,'reeds','t0','wind=1.5'),(R,'reedtops','a','wind=1'),(R,'tmolus','cloud','cloud=on'),(R,'tmolus','lifted','cloud=lifted'),(R,'hillside','a',''),(R,'dusk','a',''),
(K,'knot','c0','cut=0'),(K,'knot','c35','cut=.35'),(K,'knot','c70','cut=.7'),(K,'knot','c100','cut=1'),
(K,'peg','p0','pull=0'),(K,'peg','p50','pull=.5'),(K,'peg','p100','pull=1'),(K,'peg','p130','pull=1.3'),(K,'loose','a',''),(K,'pole','a',''),
(G,'cuptop','g0','gild=0'),(G,'cuptop','g1','gild=1'),(G,'cuptop','evening','time=evening'),(G,'cup','g0','gild=0'),
(G,'table','g0','gild=0 cloth=0'),(G,'table','g1','gild=1 cloth=0'),(G,'seat','morning','gild=0'),(G,'seat','evening','gild=1 time=evening'),(G,'seat','gold','gild=1'),
(G,'crumbs','g0','gild=0 mesh=1'),(G,'crumbs','g1','gild=1 mesh=1'),(G,'coin','a',''),(G,'coin','evening','time=evening'),
(G,'shears','cool',''),(G,'shears','warm','warm=1'),(G,'rose','g0','gild=0'),(G,'rose','g1','gild=1'),(G,'reed','g0','gild=0'),(G,'reed','g1','gild=1'),
(O,'bowls','green','patina=.88'),(O,'bowls','half','patina=.6'),(O,'bowls','golden','patina=.03'),(O,'leftovers','1957','era=1957'),(O,'leftovers','stew','era=ancient'),
(O,'brooch','a',''),(O,'bag','a',''),(O,'table','a',''),(O,'table','b','yaw=1.35'),(O,'parts','a',''),(O,'floor','1957','era=1957'),(O,'floor','ancient','era=ancient'),
(O,'cauldrons','night','era=ancient state=night'),(O,'cauldrons','day','era=ancient state=day'),(O,'stonemacro','a',''),(O,'logs','full','stones=1500'),(O,'logs','half','stones=800'),(O,'logs','low','stones=350'),
(O,'beams','a',''),(O,'rings','a',''),(O,'roof','a',''),
(K,'cart','day',''),(K,'cart','night','sky=night'),(K,'cart','flash','sky=flash'),(K,'yoke','a',''),(K,'road','a',''),(K,'wheel','a',''),(K,'ruts','a',''),(K,'macro','a',''),
(K,'orbit','45','ang=45'),(K,'orbit','135','ang=135'),(K,'orbit','225','ang=225'),(K,'orbit','315','ang=315'),(K,'top','c0','cut=0'),(K,'top','c100','cut=1'),(K,'cutlow','a','cut=1'),(K,'pegfloor','a',''),
(R,'ground','g0','gold=none'),(R,'ground','pebble','gold=pebble'),(R,'ground','clod','gold=clod'),(R,'source','a',''),(R,'meadow','a','wind=1'),(R,'goldsand','a',''),(R,'goldmacro','a',''),
(R,'hole','a',''),(R,'sprouts','shoots','stage=shoots'),(R,'sprouts','young','stage=young'),
(G,'door','g0','gild=0'),(G,'door','g1','gild=1'),(G,'apple','g0','gild=0'),(G,'apple','g1','gild=1'),(G,'grapes','g0','gild=0'),(G,'potato','a',''),
]
P=[dict(id=f'{s}-{c}-{n}',set=s,camera=c,args=a.split()) for s,c,n,a in L]
assert len({p['id'] for p in P})==len(P)
json.dump(P,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'plates.json'),'w'),indent=0); print(len(P),'plates')

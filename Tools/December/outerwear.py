"""Outerwear study. Local coordinates in mm, front at -Y, Z vertical."""
from math import *
from mathutils import Vector as P
import numpy as np
silk=mat('Down • blue charcoal','1a1b22',.635,.008,.072,1768)
sidefabric=mat('Down • windproof panels','171821',.686,0,.098,1636)
satin=mat('Down • inner shell','23253a',.43,.04,.063,1530)
elastic=mat('Down • stretch piping','13131c',.68,0,.097,1150)
webbing=mat('Harness • brushed webbing','282934',.744,0,.083,1625)
dim=mat('Down • blind stitches','31313c',.686,0,.073,950)
ink=mat('Down • chest transfer','32333e',.504,.08,.019,930)
hardware=mat('Trim • anodised','3b3d45',.31,.68)
nylon=mat('Trim • acetal','14151c',.405,.04)
bright=mat('Trim • plated','969697',.33,.75)
spun=mat('Scarf • storm blue mélange','293c60',.805,0,.27,1329,tex='data/denim.png')
sky=mat('Scarf • dyed highlights','3d527b',.884,0,.22,1445)
def samples(first,last,count):
 return [first+i*(last-first)/(count-1) for i in range(count)]
def ring(n):
 return [tau*i/n for i in range(n)]
def peak(x):return exp(-x*x)
def ease(x):
 x=min(1.,max(0.,x))
 return x*x*(3-2*x)
def sgnpow(x,f):return copysign(abs(x)**f,x)
def blend(table,t):
 # Piecewise cubic interpolation with the real distances between stations.
 i=0
 while i<len(table)-2 and table[i+1][0]<t:i+=1
 a,b,c,d=table[max(i-1,0)],table[i],table[i+1],table[min(i+2,len(table)-1)]
 span=c[0]-b[0];u=max(0.,min(1.,(t-b[0])/span))
 return tuple((1-ease(u))*b[k]+ease(u)*c[k]+u*(1-u)*span*((1-u)*(c[k]-a[k])/(c[0]-a[0])-u*(d[k]-b[k])/(d[0]-b[0])) for k in range(1,len(a)))
def pad(m,d):
 a=m.modifiers.new('Turned edge','SOLIDIFY');a.thickness=d*.001;a.offset=0
 return m
def quilt(z,channels):
 y=0
 for low,hi in zip(channels,channels[1:]):
  if low<=z<=hi:
   t=(z-low)/(hi-low)
   y=5.1*max(0.,sin(pi*t))**.45-4.9*peak((t-.008)/.043)-4.5*peak((1.008-t)/.043)
   break
 return y
def wales(zs,detail):
 return [lo+(hi-lo)*(.5-.5*cos(pi*i/detail)) for lo,hi in zip(zs,zs[1:]) for i in range(detail)]+[zs[-1]]
angles=ring(110)
body=[(655,157,120,0),(661,181,137,-3),(681,191,145,-4),(776,195,147,-5),(948,183,141,1),(1072,174,132,5),(1223,186,135,9),(1320,204,128,8),(1376,195,112,7),(1406,169,100,2),(1421,94,83,1),(1434,62,69,2)]
seams=[655,690,860,1061,1268,1381,1434]
levels=wales(seams,20)
def centerline(z):
 return 2.95*sin(.012*z)+4.72*sin(.006*z-1.6)+7.1*peak((z-965)/175)
def paper(theta,z):
 return 1.16*sin(19*theta+.021*z+sin(z*.055+2*theta))+.89*cos(.046*z+13*theta+1.4*cos(6*theta-z*.018))+.63*sin(.084*z-21*theta)*cos(theta*11+z*.017)
def torso(a,z,h=0):
 rx,ry,cy=blend(body,z)
 c,s=cos(a),sin(a)
 # Creases under the elbows, across the hem, and at the bases of the straps.
 shoulder=peak((z-1248)/106)*peak((abs(s)-.795)/.125)
 crease=sin(26*a+.008*z+.5*sin(.033*z))*peak((z-714)/54)
 diagonal=peak((z-915-67*cos(5*a+.018*z))/16)*peak((abs(s)-.7)/.24)
 drift=1.72*sin(8*a+.012*z)+1.85*cos(5*a-z*.027)
 r=h+(quilt(z,seams)+paper(a,z)+drift+2.6*crease-5.8*diagonal-6.2*shoulder)*ease((z-654)/24)*ease((1424-z)/51)
 height=z+4.3*sin(3*a+.011*z)+2.1*cos(7*a+.027*z)-2.9*s
 height+=peak((z-661)/93)*(27*abs(s)**1.96-11*max(c,0)**5)
 x=(rx+r)*sgnpow(s,.822)+.51*centerline(z)
 y=cy-(ry+r)*sgnpow(c,.843)-7.4*peak((z-815)/172)*c
 return P((x,y,height))
def chest(x,z,d=0):
 a=asin(sgnpow((x-.51*centerline(z))/(blend(body,z)[0]+d),1/.822))
 return torso(a,z,d)
grid('Overcoat • down channels',[[torso(a,z) for a in angles] for z in levels],silk,0,True,True)
for z in seams[1:-1]:
 tube('Overcoat • channel stitching',[torso(a,z,.67) for a in angles],.594,elastic,True,5)
for side in [-1,1]:
 for a in (1.43,1.77):
  tube('Panel piping',[torso(side*a,z,.49) for z in levels],.68,sidefabric,False,5)
 def slit(u,t,h=0):
  return torso(side*(1.105-.103*t+u*.078+.023*sin(t*pi)),789+172*t-5*u,5.6+h+1.4*cos(1.6*u))
 pad(grid('Self welted vertical pocket',[[slit(u,t) for u in samples(-1,1,7)] for t in samples(0,1,35)],sidefabric,0,False,False,side<0),3)
 tube('Side pocket • zip',[slit(.97,t,1.45) for t in samples(.021,.943,35)],2.36,elastic)
 tube('Side pocket • piping',[slit(-.84,t,2.1) for t in samples(.06,.945,35)],.58,dim,False,5)
 p=slit(.91,.892,2)
 ball('Side pocket • slider',p,(3.94,3.54,5.27),hardware)
 tube('Side pocket • pull',[p+P((side*(4+2.7*sin(a)),4.36*sin(a),10.7*(cos(a)-1))) for a in ring(19)],1.26,hardware,True)
 # Low triangular tucks running out from the side seam.
 def dart(t,f):
  return torso(side*(.37+.681*f+.014*t),857+135*f-50*t,3+6.6*f*(1-t*t))
 grid('Pocket • bias fold',[[dart(t,f) for t in samples(-1,1,9)]for f in samples(0,1,19)],silk,0,False,False,side<0)
# Reflective graphic on the wearer's right pocket, visible in profile.
light=mat('Pocket • reflective yarn','b5b6be',.42,.24,0,1190)
for k in range(4):
 grid('Pocket • reflective slash',[[torso(-1.22+.069*k+.105*t+.023*u,797+55*t-7*k,4) for u in [-1,1]] for t in samples(0,1,11)],light,0,False)
# Hidden two-way zip with an off-centre overlap and the snap at the bottom.
def facing(u,z,offset=0):
 m=centerline(z)+16*ease((z-1170)/160)-10*ease((850-z)/162)
 return chest(m+u*31,z,8.2+offset+1.89*cos(z*.051-1.11*u)+.92*sin(z*.091+.64*u)+2*cos(u*1.73))
flyZ=wales([655,690,860,1061,1268,1363],19)
pad(grid('Zipper • tape',[[facing(u,z,-3.6) for u in samples(-1.15,1.14,6)]for z in flyZ],elastic,0,False),3.7)
pad(grid('Half fly • padded',[[facing(u,z) for u in samples(-1,1,12)]for z in flyZ],silk,0,False),5.65)
for u in [-.944,.887]:
 tube('Fly • topstitch',[facing(u,z,3.06) for z in flyZ],.58,sidefabric,False,6)
for z in (691,876,1075,1286):
 p=facing(-.68,z,3.25)
 ball('Concealed press snap',p,(6.4,1.22,6.42),hardware if z==691 else silk)
# Small two-tone curved chest mark visible in the close-up.
ribbon=[(76,1207),(71,1201),(68,1192),(69,1185),(75,1182),(86,1185),(126,1208),(85,1197),(77,1197),(75,1201)]
mesh('Tonal transfer',[chest(x,z,2.03) for x,z in ribbon],[tuple(range(len(ribbon)))],ink)
# Sleeves shaped around slightly flexed elbows.
arm=[(805,261,-47,53),(814,261,-46,54),(878,260,-39,55),(925,262,-28,59),(1027,266,-10,66),(1095,260,5,71),(1189,240,6,69),(1302,213,3,68),(1348,197,2,63),(1386,178,4,48),(1411,151,1,24),(1419,134,2,7)]
armZ=[805,876,1001,1111,1255,1359,1419]
rings=wales(armZ,19)
def armshape(side,a,z,d=0):
 x,y,w=blend(arm,z)
 s,c=sin(a),cos(a)
 elbow=peak((z-1044)/119)
 shift=11.2*sin(2*a+.021*z+side*.55)+8.4*cos(a*3+side)
 r=w+quilt(z,armZ)*.76*ease((z-811)/95)+paper(a,z+side*55)*(1.23+elbow*.43)+1.5*sin(6*a-z*.027+side)
 for notch in [931,986,1022,1077,1161]:
  k=(z-notch-shift+side*9.5+14.7*sin(a+.004*notch))/9.2
  r+=(-6.2*peak(k)+2.75*peak((k+1.85)/1.36))*(.46+.54*max(c,0))
 r+=d
 lifted=5.2*cos(a+1.84*side)+3.6*sin(.026*z+3*a+side)
 lifted+=10.4*s*peak((z-1224)/154)+7.1*cos(a-.1)*peak((z-827)/92)
 return P((side*(x+r*s+.74*sin(.04*z+side)),y-1.04*r*c,z+lifted))
for side in (-1,1):
 grid('Sleeve • articulated',[[armshape(side,a,z) for a in ring(78)] for z in rings],silk,0,True,True,side<0)
 for z in armZ[1:-1]+[810,817]:
  tube('Sleeve • quilting',[armshape(side,a,z,.75) for a in ring(84)],.61,elastic,True,5)
 tube('Sleeve • seam',[armshape(side,-1.17,z,.62) for z in rings],.61,dim,False,5)
 tube('Cuff • outer binding',[armshape(side,a,805) for a in ring(74)],1.75,elastic,True)
 grid('Cuff • jersey',[[P((261*side+rad*sin(a),-47-rad*cos(a),z+2*cos(3*a))) for a in ring(58)]for z,rad in [(788,32),(791,36),(802,37),(820,40)]],elastic,1)
# Ribbed blue snood. Knit follows the rolled edge rather than a horizontal plane.
def snood(a,t,d=0):
 c,s=cos(a),sin(a)
 fold=3.88*sin(14*t+1.6*sin(a*2-1.42*t))+.94*sin(27*t-3*a)
 rolled=7.6*peak((t-.895)/.095)-13*ease((t-.935)/.065)
 twist=91*a+2.6*sin(3*a+4*t)-7.7*t
 rib=1.16*cos(twist)-.29*cos(2*twist)
 depth=fold+rolled+rib+1.72*cos(7*a-4*t)+d
 w=90+depth+1.6*sin(8*a+14*t)
 h=1444+103*t-43*max(0,c)**2.3+4.4*sin(3*a-1.3*t)+6.3*s+1.12*cos(15*a)
 return P((w*s,-15-(100+depth)*c,h))
knots=ring(368)
scarf=grid('Snood • chunky ribs',[[snood(a,t) for a in knots]for t in samples(.0,1,29)],spun,0,uv=[(a*7/tau+0.07*t,t*1.27+.057*sin(2*a)) for t in samples(.0,1,29) for a in knots])
scarf.data.materials.append(sky)
for j,f in enumerate(scarf.data.polygons):
 i=j%368;a=knots[i];t=(j//368+.5)/28
 if cos(91*a+2.6*sin(3*a+4*t)-7.7*t)>.99 and sin(17*a+35*t)>.72:f.material_index=1
grid('Snood • turn under',[[snood(a,1,r)+P((0,0,z)) for a in knots]for r,z in [(0,0),(-6,1),(-13,-1),(-22,-7),(-32,-26),(-49,-62)]],spun)
def band(a,t,d=0):
 s,c=sin(a),cos(a)
 bottom=1341-7*c-14*peak((abs(s)-.9)/.25)
 top=1522-30*max(0,c)**2-3*sin(a*5)+6*sin(2*a+.63)+6*s
 h=(1-t)*bottom+t*top
 folds=2.86*sin(9*a+2.66*t)+1.55*sin(6.6*t+4*a)+1.28*cos(20*a+2*sin(6*t-a))
 w=d+folds+8*sin(pi*t)-6*peak((1-t)/.048)-2.5*peak((t-.936)/.019)
 return P(((111+w)*s,-8-(129+11*c+w)*c,h))
turns=samples(0,1,33)
grid('Wind collar • quilt',[[band(a,t) for a in angles]for t in turns],silk)
for t in (0,1):
 grid('Collar • inside return',[[band(a,t,d)+P((0,0,h*(2*t-1))) for a in angles]for d,h in [(0,0),(-4,1.4),(-11,.5),(-15,-4),(-29,-22),(-46,-48)]],sidefabric,0,True,False,t==0)
tube('Folded edge',[band(a,.974,.54)for a in angles],1.16,elastic,True)
def throat(u,t,h=0):
 return band(.042+.386*t+u*(.275+.046*t),t,11.1+2.87*cos(u*pi*.54)+2.19*sin(t*4.8+u*1.63)-1.9*peak((t-.944)/.037)+h)
pad(grid('Collar • swept overlap',[[throat(u,t) for u in samples(-1,1,19)]for t in turns],silk,0,False),6.32)
for u in (-.94,.96):
 tube('Collar • edge stitching',[throat(u,t,3.54)for t in turns],.63,dim)
for a in (-.125,-.073):
 tube('Collar • black two-way zip',[band(a,t,2.1)for t in turns],2.42,elastic)
for a in (-.28,-.132):
 v=band(a,.907,2)
 ball('Neck • snap',v,(4.36,2.92,4.52),hardware)
v=band(-.072,.895,5)
ball('Neck • slider',v,(4.22,4.11,7.27),hardware)
for k in range(34):
 for side in (-1,1):
  t0=.039+k*.024+(.012 if side==1 else 0)
  begin=band(-.094+.019*side,t0,3.8)
  end=band(-.093+.006*side,t0,3.84)
  tube('Zip / teeth',[begin,end],.981,hardware,False,5)
tube('Neck • metal pull',[v+P((3.17*cos(a),-3.52,9.29*sin(a)-9.16)) for a in ring(21)],1.26,hardware,True)
# Packable hood, folded back. Raised wind flap to the wearer's left.
def hood(u,a,d=0):
 # circumferential u runs around the nape, transversal a across roll
 x=144*sin(u)+6
 y=58-131*cos(u)
 z=1427+5*cos(3*u)+12*sin(2*u)+8.1*sin(u)
 back=ease((1-cos(u))*.56)
 flare=peak((u-1.34)/.407)
 rad=40+18*back+6*sin(4*u-.6)
 r=rad+2.77*sin(7*a-2*u)+2.2*sin(9*u+3*a)+1.73*cos(16*u+1.7*sin(a))+d
 r-=9*peak((a-1.49-.55*cos(u*3))/.177)+10*peak((a-2.24-.29*sin(4*u))/.234)
 r*=.41+.59*ease((u-1.04)/.425)*ease((tau-1.04-u)/.44)
 b=cos(a)*r*(.73+.43*back)
 delta=sin(a)*r*(.84+.16*back)
 return P((x+b*sin(u)+35*flare,y-b*cos(u)+13*back,z+delta+25*flare*cos(a-.66)+14*flare))
arc=samples(1.04,tau-1.04,92)
roll=grid('Hood • folded back',[[hood(u,a) for a in ring(52)]for u in arc],silk,0,True,True,True)
roll.data.materials.append(satin)
for i,f in enumerate(roll.data.polygons):
 if 12<i%52<27:f.material_index=1
for a in [.13,.235,2.11]:
 tube('Hood • welt',[hood(u,a,1.14) for u in arc],.95,elastic)
for u in (2.53,3.75):
 tube('Hood • crown seam',[hood(u,a,1.2) for a in ring(52)],.78,sidefabric,True)
for s in (-1,1):
 points=[(s*104,-75,1471),(s*109,-89,1434),(s*119,-98,1402),(s*126,-110,1361),(s*127,-112,1322)]
 tube('Hood drawcord',points,1.53,elastic)
 ball('Hood cord lock',points[1],(5.18,7.52,9.48),nylon)
 tube('Hood aglet',[points[-1],(s*128,-113,1309)],2.61,hardware)
def schoolbag():
 cloth=mat('Bag • woven grey canvas','41414d',.698,.018,.104,1252)
 graphite=mat('Bag • reinforced base','343341',.676,0,.108,1265)
 bead=mat('Bag • bound piping','272632',.615,0,.081,1281)
 yellow=mat('Tag • fluorescent','e3f603',.296,.057,.04,1370)
 black=mat('Tag • eyes','191822',.32)
 for s in [-1,1]:
  # Body-contact harness over shoulders. Distance-keyed to keep the curve smooth.
  track=[(0,89,158,1273),(1,119,118,1344),(2,145,73,1399),(3,149,10,1423),(4,148,-51,1406),(5,146,-87,1368),(6,143,-105,1319),(7,132,-103,1266),(8,131,-98,1205),(9,133,-100,1140),(10,138,-95,1086),(11,151,-80,1041),(12,170,-50,995),(13,185,-9,955),(14,181,43,921),(15,158,101,887),(16,118,167,860)]
  def shoulder(k,u,d=0):
   center=P(blend(track,k))
   tangent=(P(blend(track,k+.016))-P(blend(track,k-.016))).normalized()
   normal=tangent.cross(P((1,0,0))).normalized()
   normal=(normal+P((.51*ease((k-3)/4),0,0))).normalized()
   axis=normal.cross(tangent).normalized()
   width=23.68-10.9*ease((k-9)/1.8)
   off=4.4*cos(1.33*u)+d+1.4*sin(3*k+.5*u)
   v=center+normal*off+axis*(u*width)
   return P((s*v.x,v.y,v.z))
  ts=samples(0,16,96)
  pad(grid('Bag • padded shoulder strap',[[shoulder(k,u) for u in samples(-1,1,7)] for k in ts],webbing,0,False,False,s<0),10.4)
  for u in [-1,1]:
   tube('Bag • shoulder binding',[shoulder(k,u,4.14) for k in ts],1.9,bead)
   tube('Bag • double topstitch',[shoulder(k,u*.814,5.25)for k in ts],.47,dim,False,5)
  for k in (9.22,9.74):
   tube('Bag • strap slide',[shoulder(k,u,7.44)for u in samples(-1.105,1.105,11)],3.16,nylon)
  for u in (-1.105,1.105):
   tube('Bag • slider upright',[shoulder(k,u,7.44)for k in samples(9.22,9.74,7)],3.12,nylon)
 # The top droops toward the camera. The two zips track separate curved seams.
 profile=[(0,0,1328),(1,62,1321),(2,110,1293),(3,140,1232),(4,153,1157),(5,157,1075),(6,156,967),(7,149,895),(8,111,859),(9,0,846)]
 def bodypoint(t,y,f=1,d=0):
  a=abs(t);x,z=blend(profile,a)
  x=copysign(x,t)*f;z=1060+(z-1060)*f
  drift=2.2*sin(x*.073+.043*y)*cos(z*.026)+1.4*sin(4*t+.083*y)
  top=ease((z-1154)/154)
  r=drift+3.1*cos(2*t-1.11*y/91)-11.2*peak((x-8)/28)*top
  x+=copysign((r+d)*ease(abs(x)/119),x)
  z+=d*cos(t*pi/9)+.937*r*top-12*top*peak((x-13)/35)
  y+=.18*(1036-z)+f**3*(2.84*sin(t*4.77)+.28*r)
  return P((x,y,z))
 section=samples(-9,9,97)[:-1]
 layers=[(113,.71),(117,.92),(132,.983),(149,1),(182,1),(219,.978),(232,.982),(237,.944),(244,.952),(282,.924),(304,.878),(325,.735),(339,.523),(345,.31),(347,.145),(347.4,.052)]
 grid('Bag • creased crown',[[bodypoint(t,y,f) for t in section] for y,f in layers],cloth,1,True,True)
 for y,f,r in [(141,.999,2.4),(224,.985,2.74),(286,.924,1.85)]:
  tube('Bag • welting',[bodypoint(t,y,f,1.32)for t in section],r,bead,True)
 for y,f,t0 in [(184,1,-4.08),(259,.949,-4.49)]:
  ts=samples(-5.84,5.84,99)
  tube('Bag • coil zip',[bodypoint(t,y,f,1.5)for t in ts],2.65,bead)
  tube('Bag • narrow piping',[bodypoint(t,y-4.39,f,1.27)for t in ts],1.18,graphite)
  p=bodypoint(t0,y,f,4.3)
  ball('Bag • zip slider',p,(4,4.75,7.05),nylon)
  tri=[(-1.3,1,0),(-3.2,-4,-10),(-5.4,-7.2,-22),(-5.9,-6,-24),(-5.5,10,-22),(-5.1,10.5,-20),(-3,6,-9),(-1.3,3,0)]
  tube('Bag • triangular pull',[p+P(v)for v in tri],1.3,bright,True,7)
 for s in (-1,1):
  def sidepouch(u,v):
   y=204+73*u
   z=889+169*v+24*u-11*cos(1.64*u)
   x=141+23.4*cos(1.44*u)+3.6*sin(2.91*v+5*u)-7.2*peak(v/.18)-3.4*peak((1-v)/.044)
   return P((s*x,y,z))
  pad(grid('Bag • bottle sleeve',[[sidepouch(u,v)for u in samples(-1,1,25)]for v in samples(0,1,14)],graphite,0,False,False,s<0),1.75)
  for t in [1,.949]:
   tube('Bag • gathered mouth',[sidepouch(u,t)for u in samples(-1,1,27)],3.64,bead)
 # front pocket and its folded overhang
 def face(a,k,f=1):
  x=114*sgnpow(sin(a),.285)*f
  z=958+82*sgnpow(cos(a),.308)*f+3.46*sin(x*.035)+.9*cos(x*.08+k)
  return P((x,332+46*k-11*(x/118)**2+.08*(980-z)+1.68*f**4*sin(3.82*a+1.5*k),z))
 grid('Bag • rectangular front pocket',[[face(a,k,f)for a in ring(72)]for k,f in [(-1.25,1),(-.78,1),(.41,1),(.75,.988),(.89,.936),(.96,.75),(1,.445),(1,.22)]],graphite,1,True,True)
 def flap(u,v):
  return P((116*u,377-38*v**6+4.41*sin(v*pi)-11.2*u*u+1.26*sin(9*u-3*v),996+58*v+10.7*u*u+2.55*sin(6*u+v)))
 pad(grid('Bag • rain flap',[[flap(u,v)for u in samples(-1,1,35)]for v in samples(0,1,15)],cloth,0,False,False,True),3.7)
 for t in (.064,.143):
  tube('Bag • topstitch',[flap(u,t)+P((0,2.1,0))for u in samples(-1,1,39)],.7,dim)
 # double chain, disk and enamel smile
 center=P((-109,380,912))
 a=P((.971,.239,0));b=P((0,0,1));normal=P((-.239,.971,0))
 def badgept(x,z,h=0):return center+a*x+b*z+normal*h
 for i in [0,1]:
  chain=[badgept(2*i+6-6*t+4*sin(4*t),28+63*t,-8*t-17*t*t)for t in samples(0,1,19)]
  tube('Key fob • ball chain',chain,.845,bright,False,6)
 grid('Key fob • lemon reflector',[[badgept(r*cos(t),r*sin(t),w) for t in ring(56)]for r,w in [(24,-2.61),(27,-2.44),(28,0),(27,2.55),(23,3.01),(16,3.35),(7,3.51)]],yellow,0,True,True,True)
 tube('Key fob • moulded bead',[badgept(24*cos(t),24*sin(t),3.15)for t in ring(53)],.76,yellow,True)
 ball('Key fob • eyelet',badgept(1,24,3),(2.3,1.93,2.46),bright)
 for x in (-7.7,7.7):
  ball('Key fob • oval eye',badgept(x,6.6,3.6),(2.5,.57,5.34),black,(0,0,.241))
 tube('Key fob • smile',[badgept(15*cos(t),-15*sin(t)+1,3.68)for t in samples(.206,pi-.206,21)],1.06,black)

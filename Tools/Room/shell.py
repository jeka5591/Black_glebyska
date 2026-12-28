group('Floor')
for i in range(23):
 y=-1925+87.5+i*175
 x=-1516
 while x<1510:
  w=min(1518-x,random.uniform(270,1190) if x==-1516 else 1220)
  box('Brushed laminate',(x+w/2,y,-8),(w-.24,174.78,16),oak,.63)
  x+=w
group('Walls')
theta=atan2(980,1230)
def profile(x):return min(2580,2580-(x-280)*980/1230)
for i in range(22):
 z=i*120+60
 if z<2020:
  for a,b in [(-1925,-1720),(-900,-460)]:box('Lining',(-1524,(a+b)/2,z),(28,b-a,119.7),pine,3.8)
 else:box('Lining',(-1524,-1192,z),(28,1465,119.7),pine,3.8)
 if z<1660:box('Lining',(1524,0,z),(28,3850,119.7),pine,3.8)
 x=min(1520,280+(2640-i*120)*1230/980)
 box('Gable',((x-1510)/2,-1938,z),(x+1510,26,119.7),pine,4)
box('Linen',(-1523,732.5,1290),(26,2385,2580),wall)
for a,b,c,d in [(-1510,-844,0,2580),(286,1510,0,1600),(-844,286,0,805),(-844,286,2195,2580)]:
 box('Linen',((a+b)/2,1938,(c+d)/2),(b-a,26,d-c),wall)
solid(mesh('Slant infill',[(286,1925,1600),(1510,1925,1600),(286,1925,2577)],[(0,1,2)],wall),23)
for x,y,l,a in [(-1499,510,2830,1),(1499,0,3840,1),(-139,1912,2740,0),(0,-1912,3010,0)]:
 box('Baseboard',(x,y,30),((21,l,60) if a else(l,23,60)),pine,3)
for i in range(15):
 box('Loft',(-1510+(i+.5)*1790/15,0,2593),(1790/15-.1,3850,26),pine,3)
for i in range(13):
 d=(i+.5)/13
 box('Rafter',(280+1230*d+8.1,0,2580-980*d+10.2),(hypot(980,1230)/13-.1,3850,26),pine,3,(0,theta,0))
for x in [-1500,1500]:
 for y in [-1916,1916]:box('Joint',(x,y,profile(x)/2),(20,21,profile(x)),pine,4)
box('Trim',(-1500,-460,1290),(16,28,2580),pine,2)
star=mat('Phosphor','c3d49a',.6,glow=.22)
def sticker(base,u,v,r):
 a=random.random()*tau
 pts=[P(base)+r*(1 if i%2==0 else .44)*(P(u)*cos(t+a)+P(v)*sin(t+a)) for i,t in enumerate(circ(10))]
 mesh('Star',pts,[tuple(range(10))],star)
for i in range(19):
 x=random.uniform(410,1305);y=random.uniform(-1140,1340)
 sticker((x,y,profile(x)-1),(0,1,0),(cos(theta),0,-sin(theta)),random.uniform(16,39))
group('Closed door')
for y in [-1748,-872]:box('Pine casing',(-1498,y,1029),(34,64,2058),pine,4)
box('Lintel',(-1498,-1310,2052),(34,954,74),pine,4)
for y in [-1717,-903]:box('Rebate',(-1516,y,1010),(86,12,2020),brown,2)
def side(z):return -1072-155*sin(pi*(z-173)/1680)
# Front surface aligned to a common UV layout
def panel(lines):
 p=[];uv=[];fs=[]
 for z,l,r in lines:p.extend([(-1506,l,z),(-1506,r,z)])
 for i in range(len(lines)-1):
  f=[2*i,2*i+1,2*i+3,2*i+2];fs.append(f)
  for j in f:uv.append((p[j][2]/2060,(p[j][1]+1720)/830))
 solid(mesh('Veneer',p,fs,cherry,uv),35)
heights=seq(173,1853,40)
panel([(z,-1709,side(z))for z in heights])
panel([(z,-1072,-911)for z in heights])
for a,b in [(8,173),(1853,2015)]:panel([(z,-1709,-911)for z in [a,b]])
glass=mat('Smoky glazing','254662',.17,.23,alpha=.52)
mesh('Glass',[(-1512,side(z),z)for z in heights],[tuple(range(41))],glass)
tube('Beading',[(-1504,side(z),z)for z in heights],7,cherry)
tube('Beading',[(-1504,-1072,z)for z in (173,1853)],6,cherry)
box('Light well',(-1630,-1150,1010),(16,389,1900),mat('Blue dusk','395b84',.6,glow=.42))
tube('Rail',[(-1580,-1320,610),(-1580,-992,946)],16,iron)
for z in [420,660]:ring('Scroll',(-1574,-1133,z),(0,110,0),(0,0,180),5,iron)
for z in [335,1694]:tube('Hinge',[(-1482,-1711,z+t) for t in (0,99)],7,steel,16)
for z in [878,946]:tube('Spindle hole',[(-1507,-970,z),(-1504,-970,z)],9,ink,18)
for z in [210,921]:
 box('Socket',(-1495,-682,z),(30,83,85),ivory,6)
 if z==210:
  tube('Shuko',[(-1482,-682,z),(-1477,-682,z)],21,wall,32)
  for y in (-692,-672):tube('Pin',[(-1478,y,z),(-1476,y,z)],3,black)
 else:box('Rocker',(-1477,-682,z),(11,49,60),white,2,(0,-.074,0))
face('Chart',[(-1509,y,z)for y,z in [(-321,1320),(104,1320),(104,1936),(-321,1936)]],mat('Chart',tex='poster.png'))
group('Window')
day=mat('North light','fff8ea',.76,glow=3.1)
sheer=mat('Roller blind','fff4df',.84,glow=1.48)
for x in [-836,-279,278]:
 box('Timber sash',(x,1925,1500),(51,123,1418),cherry,3)
for z in [818,2185]:box('Sash',(-279,1926,z),(1136,120,54),cherry,4)
for x in [-558,0]:
 box('Glazing',(x,1965,1500),(526,4,1320),day)
 for j in range(20):box('Shade',(x,1890,872+j*66),(501,2,33),sheer,.65)
 for z in [851,2150]:tube('Roller',[(x+t,1884,z)for t in [-250,250]],10,ivory)
 ring('Cord',(x+240,1864,1790),(8,0,0),(0,0,358),1.25,white,60)
box('Windowsill',(-279,1834,804),(1288,282,41),cherry,5)
for i in range(14):
 x=-830+i*79
 box('Radiator',(x,1841,404),(74,104,550),ivory,8)
 box('Vent',(x,1841,680),(65,80,5),iron,2)
 for j in range(5):box('Grating',(x,1808+j*16,683),(67,5,4),ivory,1)
for z in [186,630]:tube('Pipe',[(-990,1841,z),(361,1841,z)],17,white)
for x,h in [(-485,185),(122,307)]:
 box('Plinth',(x,1787,844),(111,93,37),black,5)
 box('Plaque',(x,1739,844),(62,3,21),gold,1)
 tube('Cup',[(x,1787,861+h*u)for u in [0,.03,.13,.28,.44,.47,.54,.67,.91,.98,1]],[38,39,13,9,16,11,25,37,47,45,48],gold,32)
 for k in (-1,1):
  ring('Handle',(x+41*k,1787,861+h*.79),(22,0,0),(0,0,h*.18),3,gold)
  if h>200:solid(grid('Ribbon',[[(x+k*(53+j*5),1787-38*j+t,861+h*(.89-j*.24))for t in (-10,10)]for j in range(4)],red if k>0 else green,False,False),1)
tube('Pot',[(-709,1788,z)for z in (825,911,919)],[37,53,53],white,24)
for a in circ(17):
 h=random.uniform(24,87)
 ball('Leaf',(-709+cos(a)*42,1788+sin(a)*42,921+h*.6),(19,7,h),green,.94,10,(0,1.1-h/115,a))
for j in range(3):box('Notebook',(-215,1771,834+j*13),(213,144,13),[navy,white,ivory][j],2,(0,0,.24-j*.13))

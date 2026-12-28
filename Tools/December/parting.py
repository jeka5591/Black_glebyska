# The first row follows the hairline from the centre part, tracking behind the ear.
import random
rng=random.Random(582)
G=[
[(0,-100,1690),(23,-97,1693),(44,-88,1686),(59,-76,1669),(67,-65,1648),(73,-54,1629),(74,-43,1613),(73,-39,1601),(73,-29,1589),(71,-14,1571),(64,-8,1556)],
[(0,-104,1703),(22,-103,1704),(46,-95,1693),(60,-86,1683),(69,-69,1658),(75,-54,1635),(77,-40,1620),(78,-28,1612),(78,-15,1597),(77,-7,1573),(71,-2,1551)],
[(0,-92,1715),(23,-101,1717),(44,-92,1709),(61,-80,1691),(73,-62,1667),(79,-47,1642),(82,-33,1625),(82,-19,1612),(81,-8,1591),(76,1,1565),(67,6,1544)],
[(0,-63,1728),(23,-69,1729),(42,-69,1719),(62,-61,1699),(77,-47,1675),(83,-36,1650),(85,-21,1626),(84,-7,1607),(81,4,1582),(76,15,1556),(66,19,1533)],
[(0,-27,1736),(24,-34,1734),(46,-35,1721),(66,-29,1704),(79,-19,1682),(86,-12,1654),(88,0,1626),(85,12,1598),(80,20,1574),(73,28,1548),(61,37,1524)],
[(0,12,1734),(27,9,1731),(51,11,1718),(67,9,1700),(78,11,1677),(83,14,1651),(83,24,1624),(80,30,1598),(73,38,1572),(68,47,1541),(56,51,1521)],
[(0,47,1724),(18,48,1722),(40,47,1712),(57,45,1695),(67,45,1675),(73,45,1649),(73,51,1623),(69,55,1597),(65,60,1571),(58,62,1542),(49,63,1516)],
[(0,74,1702),(12,72,1703),(27,73,1695),(40,72,1681),(48,73,1661),(54,73,1640),(56,73,1619),(54,76,1591),(51,75,1568),(44,75,1541),(35,73,1513)],
[(0,87,1676),(8,86,1676),(15,88,1673),(24,87,1663),(31,88,1647),(33,89,1627),(34,87,1600),(32,87,1578),(30,85,1553),(27,82,1535),(21,79,1514)],
[(0,93,1640),(3,93,1637),(5,94,1631),(7,94,1621),(9,94,1604),(10,94,1591),(11,93,1578),(11,92,1559),(10,89,1545),(9,86,1527),(6,84,1515)],
[(0,94,1623),(0,94,1616),(0,94,1604),(0,94,1595),(0,93,1586),(0,93,1575),(0,92,1564),(0,90,1551),(0,89,1538),(0,86,1526),(0,84,1514)]]
mats=[mat('Hair / chestnut %02d'%j,k,.553+.03*(j%3),.015,.082,1270) for j,k in enumerate(['1d1617','241b1b','271d1d','2d2020','392a26','432f2a','543f36','66483a'])]
for m in mats:m.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.22
# make part slightly offset; vectors flow diagonally across the temple.
def sweep(u,t,s,r=0):
 u=max(0,min(10,u));k=min(9,int(u))
 x,y,z=cubic([cubic(G[min(10,max(0,k+j))],t) for j in [-1,0,1,2]],1+u-k)
 x=s*x+(-7.3+2.6*sin(.62*u))*exp(-.51*t)*max(0,1-.115*u)
 z+=1.2*(1-exp(-t*3.4))*exp(-.056*t*t)-2.5*exp(-t*3)*max(0,1-.15*u)
 z+=(1.68*s+.63*sin(u))*sin(t*.411)
 n=P((x, .72*y, z-1625)).normalized()
 x+=s*1.38*sin(.495*t)*exp(-((u-3)/2)**2)
 y+=2.72*exp(-((u-.61)/.72)**2)
 z-=5.9*max(0,(z-1690)/46)
 z+=.84*sin(4*t+2.6*s)*exp(-(u/.83)**2)
 z+=.87*s*exp(-((t-.97)/2)**2)
 return P((x,y,z))+n*float(r)
for s in [-1,1]:
 R=[[sweep(u,t,s,-1.36) for t in np.linspace(0,10,57)] for u in np.linspace(0,10,62)]
 grid('Root / brushed back',R,mats[0],0,False,False,s<0)
 for idx in [0,-1]:
  rs=R[idx]
  grid('Hairline / soft return',[rs,[p-P((p.x*.06,p.y*.064,(p.z-1622)*.08)) for p in rs]],mats[0],1,False,False,idx<0)
 # Packed ribbons and continuous filaments following the same curved guides
 bundles=[([],[]) for _ in mats]
 for j in range(77):
  u=.04+(9.92*j/76)+rng.uniform(-.031,.031)
  span=rng.uniform(.09,.182);drift=rng.uniform(-.067,.105)
  start=rng.uniform(.011,.09) if j>1 else .018
  end=rng.uniform(9.38,10.05)
  loft=rng.uniform(.02,1.91)
  phase=rng.uniform(0,tau)
  def pos(q,b,l):
   t=start+(end-start)*q
   a=u+b*span*(1-.98*q**7)+drift*sin(pi*q)+.045*sin(10*q+phase)*sin(pi*q)
   h=(loft+.87*(1-b*b)+l+.65*sin(6.6*q+phase))*min(1,11*q)*(1-.59*q**7)
   return sweep(a,t,s,h)
  rows=[[pos(q,b,0) for q in np.linspace(0,1,30)] for b in np.linspace(-1,1,6)]
  grid('Combed section',rows,mats[rng.choice([1,1,2,2,3,3,4])],0,False,False,s<0)
  for _ in range(6):
   vv,ff=bundles[rng.choice([0,1,2,2,4,4,5,5,6,7])]
   width=rng.uniform(.063,.19);b=rng.uniform(-1,1)
   lift=rng.uniform(.21,1.08)+(.91 if j<4 else 0)
   for i,q in enumerate(np.linspace(rng.uniform(.01,.21),rng.uniform(.81,1.012),27)):
    v=pos(q,b+.14*sin(6*q),lift)
    n=P((v.x,v.y,v.z-1622)).normalized()
    m=n.cross(P((.37,.7,.53))).normalized()
    r=width*(1-.94*q**7)
    a=len(vv)
    vv.extend((v+n*float(r),v-(.62*n+.91*m)*float(r),v-(.62*n-.91*m)*float(r)))
    if i:
     for e in range(3):ff.append([a+e-3,a+(e+1)%3-3,a+(e+1)%3,a+e])
 for j,(vv,ff) in enumerate(bundles):
  if vv:mesh('Fine strands',vv,ff,mats[j])
# soft halo of temple hairs
for s in [-1,1]:
 vv=[];ff=[]
 for j in range(141):
  p0=rng.random()**2*5.45
  curl=rng.uniform(-.51,.69)
  height=rng.uniform(.8,5.84)
  width=rng.uniform(.034,.091)
  a=rng.uniform(.096,3.8);b=rng.uniform(max(a+1.23,5.4),9.9)
  for i,t in enumerate(np.linspace(a,b,24)):
   q=i/23
   centre=sweep(p0+curl*sin(q*pi),t,s,.31+height*sin(pi*q)**.62)
   r=width*(1-.96*q)
   k=len(vv)
   vv.extend([centre+P((0,-r,0)),centre+P((0,r,-r)),centre+P((r,r,r))])
   if i:
    for m in range(3):ff.append([k-3+m,k-3+(m+1)%3,k+(m+1)%3,k+m])
 mesh('Loose strands',vv,ff,mats[3])
# Thin, soft roots where the hair leaves the skin.
for s in [-1,1]:
 vv=[];ff=[]
 for i in range(358):
  t0=rng.random()*4.95
  a=sweep(0,t0,s)
  d=rng.uniform(1,4.6)
  a+=P((-.11*s*d,-.61,-d))
  b=sweep(rng.uniform(.09,.51),t0+.21,s,rng.uniform(.08,1.4))
  c=sweep(rng.uniform(.52,1.28),t0+.38,s,rng.uniform(.2,1.56))
  r=rng.uniform(.03,.094)
  for j,f in enumerate(np.linspace(0,1,8)):
   v=a*float((1-f)**2)+b*float(2*f*(1-f))+c*float(f*f)
   k=len(vv)
   w=r*float(.35+.65*sin(pi*f))
   vv.extend([v+P((0,-w,0)),v+P((-w,w,.45*w)),v+P((w,w,-.45*w))])
   if j:
    for m in range(3):ff.append([k-3+m,k-3+(m+1)%3,k+(m+1)%3,k+m])
 mesh('Hair / soft hairline',vv,ff,mats[3])

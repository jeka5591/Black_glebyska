"""Continuous double-layered dark neck warmer with soft gathered folds."""
charcoal=mat('Snood / midnight wool','171720',.81,0,.288,1780)
rim=mat('Snood / seam','1c1c23',.81,0,.164,1930)
profile=[(82,77,1342),(98,98,1347),(107,110,1362),(108,111,1389),(117,120,1411),(109,108,1421),(116,114,1429),(123,120,1450),(117,117,1465),(110,108,1474),(110,106,1480),(115,111,1493),(111,105,1507),(97,91,1516),(79,76,1517),(59,55,1511),(46,46,1492),(45,42,1451),(45,42,1383)]
angles=np.linspace(0,tau,384,endpoint=False)
def point(t,a,lift=0):
 x,y,z=cubic(profile,t)
 co=cos(a);si=sin(a)
 f=max(0,min(1,(z-1359)/120))
 bias=si*(6+5*sin(t*.4))+4.1*sin(4*a+t*.71)+1.4*cos(11*a-t*.53)+3.8*cos(3*a+.16*t)+1.38*sin(7*a+.28*t)
 d=3.1*sin(6*a+.4*t)+.96*cos(8*a+.27*t)+.68*cos(167*a+sin(t*.72))+.13*cos(86*a)+lift
 return ((x+d)*si, -21-(y+d)*co,z+bias+f*(17.6-14*co)+3.6*sin(a*2-.25*t))
grid('Snood / brushed merino',[[point(t,a) for a in angles]for t in np.linspace(0,len(profile)-1,78)],charcoal,0,True,True)
for t in (2.1,13.2):
 tube('Snood / edge',[point(t,a,.16)for a in angles],.81,rim,True,5)

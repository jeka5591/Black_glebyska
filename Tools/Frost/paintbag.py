"""Generate nylon print and a goal-net pattern. Re-running is optional."""
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as blur
from pathlib import Path
import numpy as np
rng=np.random.default_rng(451)
D=Path(__file__).parent
n=1024
v,u=np.mgrid[0:n,0:n].astype('f')
def noise(s):
 a=blur(rng.normal(size=u.shape).astype('f'),s,mode='wrap')
 return a/max(.01,a.std())
def store(stem,g):
 c=np.stack([g*.985,g+1,g+11.5],axis=2)
 c+=2.2*noise(.4)[:,:,None]+(2.6*np.cos(2.7*u+v))[:,:,None]
 Image.fromarray(np.uint8(np.clip(c,0,254))).save(D/(stem+'.png'))
def splatter():
 x=Image.new('L',(n,n),0)
 d=ImageDraw.Draw(x)
 for k in range(153):
  x0,y0=rng.uniform(-15,n+15,2)
  a=rng.uniform(-.45,.65)+.81
  r=rng.uniform(8,59)
  col=int(rng.choice([9,19,29,69,101,177,223,203]))
  for j in range(39):
   w,h=rng.normal(size=2)*[r,r*.28]
   cx,cy=x0+np.cos(a)*w+np.sin(a)*h,y0-np.sin(a)*w+np.cos(a)*h
   r0=r*rng.uniform(.09,.34) if j<8 else rng.uniform(.7,3.8)
   points=[]
   for b in np.linspace(0,np.pi*2,15):
    s=rng.uniform(.36,1.56)
    xx=.92*r0*np.cos(b)*s;yy=.52*r0*np.sin(b)*s
    points.append((cx+np.cos(a)*xx+np.sin(a)*yy,cy-np.sin(a)*xx+np.cos(a)*yy))
   d.polygon(points,fill=col)
 return np.asarray(x).astype('f')
q=splatter()
shades=noise(12)*8+noise(4)*4+noise(2)*2
g=np.where(q>0,q,35+shades)+noise(6)*6
store('pack_camo',g)
# Stadium mesh in perspective, cut through with spokes of a soccer motif.
X=(u-518)/502;Y=(v-617)/399
R=np.hypot(X,Y)
a=np.arctan2(Y,X)+.09*R
net=Image.new('L',(n,n),0)
p=ImageDraw.Draw(net)
for j in range(-2,33):
 for i in range(-2,29):
  pts=[]
  for t in np.arange(6)*np.pi/3:
   x=i*45+30*np.cos(t);y=(j+(i%2)*.5)*43.3+25*np.sin(t)
   x+=21*np.sin(y*.005+x*.004)
   y+=.00032*(x-500)**2-14*np.cos(y*.01+x*.006)
   pts.append((x,y))
  p.line(pts+[pts[0]],154,5)
  p.line(pts+[pts[0]],221,2)
lace=np.asarray(net)
streak=noise(7)+.4*noise(1.7)
strength=np.clip(.76-.0007*v+.23*np.cos(a*11)+.133*streak,.08,.91)
back=39+10*streak+18*np.sin(a*7)
g=back+np.minimum(lace*strength,151)+9*noise((1,9))
g=np.where((R>.7)&(np.sin(a*23)>-.25)&(q>59),g*.44+q*.5,g)
for r in [.74,.89,1.05,1.33]:
 g+=24*(np.abs(R-r)<.012)*(np.cos(a*13)>.04)
g+=66*(np.cos(8*a+.4)>.93)*(R>.69)
store('pack_net',g)

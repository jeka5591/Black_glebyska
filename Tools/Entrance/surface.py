"""Generate colour, tangent normal and packed roughness/metalness maps in metres."""
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from scipy.ndimage import gaussian_filter as blur, map_coordinates, distance_transform_edt
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
Path('maps').mkdir(exist_ok=True)
def setup(W,H,seed):
 global x,y,w,h,rng,fx,fy
 w,h=W,H
 rng=np.random.default_rng(seed)
 fy,fx=np.mgrid[0:h,0:w].astype(np.float32)
 x=(fx+.5)/w;y=1.-(fy+.5)/h
def rgb(v):return v[...,None]
def unit(a):return np.clip(a,0.,1.)
def noise(a,b=None):
 if b is None:b=a
 if a==b==1:return rng.standard_normal((h,w),dtype='f')
 H,W=max(int(h/b),2),max(int(w/a),2)
 sm=rng.standard_normal((H,W),dtype='f')
 return np.asarray(Image.fromarray(sm).resize((w,h),Image.Resampling.BICUBIC))
def g(v):return np.exp(-v**2)
def rect(X,Y,W,H,distort=0,soft=1):
 return unit((.5-np.maximum((np.abs(x-X)-.5*W)*w,(np.abs(y-Y)-.5*H)*h)/soft)+distort)
def tint(c,msk,new):
 a=rgb(unit(msk))
 return c*(1.-a)+a*new
def wrapped(a):
 # Match the ends of repeating plaster and cast surfaces without mirroring an entire texture.
 a=a.copy()
 for axis in (0,1):
  X=np.swapaxes(a,0,axis)
  n=X.shape[0]//9
  u=np.linspace(0.,1.,n,dtype=np.float32)[:,None,None]
  alpha=u*u*(3-2*u)
  X[-n:]=X[-n:]*(1-alpha)+X[:n][::-1]*alpha
 return a
def save(p,a,q=91):
 if p.rstrip('MN') in ('Stone','Asphalt','Green','Lime','Lift','Facade','Rail','Frame','Alloy'):
  a=wrapped(a)
 Image.fromarray(np.uint8(np.clip(a+.5,0,255))).save('maps/'+p+'.jpg',quality=q,subsampling=0,optimize=False)
def write(name,col,height=None,k=.15,rough=None,metal=0,q=91):
 save(name,col,q)
 if rough is not None:
  save(name+'M',np.stack([np.broadcast_to(v,(h,w))for v in [255,rough,metal]],axis=-1),88)
 if height is not None:
  b,a=np.gradient(height)
  n=np.stack((-a*k,b*k,np.ones_like(a)),2)
  save(name+'N',127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True),91)
 print(name,flush=True)
def scratches(count,scale=12,sy=1,width=1,region=(0,0,1,1)):
 im=Image.new('L',(w,h));d=ImageDraw.Draw(im)
 x0,y0,x1,y1=region
 for i in range(count):
  px,py=rng.uniform([x0,1-y1],[x1,1-y0])*[w,h];u,v=rng.normal(size=2)*[scale,sy*scale]
  d.line([(px,py),(px+.49*u,py+.5*v+.63*rng.normal()),(px+u,py+v)],fill=int(rng.uniform(35,225)),width=int(rng.uniform(1,width+1)))
 return np.float32(im)/255
def font(px):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(px))
def torn(s,base,noise1,noise2,cuts):
 return unit(s*(1.3+.57*noise1+.42*noise2+.51*base-.81*cuts))
def maker(name,W,H,seed):
 setup(W,H,seed)
 a=noise(1);b=noise(2.4);d=noise(39);s=noise(8);k=noise(138);drips=noise(5,157)
 chip=noise(3.9)
 rub=noise(28,92)
 edge=np.minimum(np.minimum(x,1.-x)*w,np.minimum(y,1.-y)*h)
 ox=g(edge/8);chafed=g(edge/3)
 grime=g(y/.065)*(1+.15*k+.16*drips+.1*d+.05*s)
 light=2.6*a+2.6*b+1.6*s+1.7*d+2.1*k+1.43*drips+1.48*rub
 light+=grime*(6+4*d+4*b+1.6*s)-ox*7
 sc=scratches(int(W*.32),19,2)
 corner=unit((.8*b+.54*d+.65*chip+.47*a-2.73+ox*1.14+grime*.60)*1.8)
 wear=np.zeros_like(x);nick=0;gum=0;spot=0
 if name=='Stile':
  # The pale outline below the CYFRAL reader and vertical scars by the cylinder.
  wear=g((x-.55)/.27)*g((y-.53)/.095)
  wear+=.4*g((x-.59)/.24)*g((y-.675)/.105)
  X=(x-.541)*w;Z=(y-.529)*h
  t=unit((np.maximum(abs(X)/46,abs(Z)/135)-.85)*8)*unit((1.13-np.maximum(abs(X)/46,abs(Z)/135))*7)
  rag=noise(5.2)+noise(12)+.51*noise(2.2)
  nick=unit((t*(1+.49*rag+.3*d)-.77)*2.9)
  for X,Y,L in [(.689,.488,44),(.82,.481,28),(.41,.478,20),(.585,.558,17),(.57,.825,24),(.64,.418,10)]:
   nick+=unit((g(((x-X)*w+Z*.046)/5.)*g((y-Y)*h/L)+.073*rag-.37)*1.77)
  for X,Y in [(.45,.826),(.692,.827),(.45,.785),(.692,.785)]:
   spot+=g((x-X)*w/4.7)*g((y-Y)*h/4.5)
  gum=rect(.571,.806,.256,.052,.09*rag,4)
  sc+=scratches(245,14,1.66,1,(.36,.41,.8,.666))
  light-=5.9*wear+gum*(4+1.4*d)+47*spot
  light+=wear*(2.9*s+3.1*chip)
 if name=='Leaf':
  wear=g((x-.061)/.081)*g((y-.419)/.098)
  light-=7*wear
  sc+=scratches(92,8,2,2,(0,.3,.14,.53))
  # slim white scrapes on the leading edge and wind-driven rain below the glazing
  for X,Y,L in [(.066,.792,.029),(.05,.81,.008),(.924,.91,.032),(.952,.186,.045),(.073,.728,.006)]:
   nick+=unit((g(((x-X)+.008*(y-Y))/.0012)*g((y-Y)/L)-.27+.04*b)*1.5)
  light-=g((x-.505)/.14)*g((y-.533)/.109)*(.87+drips)*2.34
 if name=='Utility':
  wear=g((x-.07)/.04)*g((y-.46)/.068)
  light-=6*wear
 base=np.array([66,43,47],'f') if name!='Back' else np.array([63,42,42],'f')
 chips=unit(.5*sc+corner*.47+nick+.018*chafed)
 col=base+rgb(light)+rgb(grime)*[2,5,5]+rgb(chips)*[112,107,99]+rgb(sc)*[27,26,20]
 col=tint(col,unit(nick)*.87,rgb(light)+[205,191,169])
 col=tint(col,corner*unit(d+.18)*.77,rgb(light*1.19)+[128,75,47])
 height=.23*b+.14*a+.28*s+.13*d-.86*chips-.68*nick-.73*sc-.4*gum-1.6*spot
 write(name,col,height,.207,97+5.4*d+5.1*drips+3*b+23*grime+5*ox-23*wear-23*chips+9*rub,54+78*chips)
def steel():
 setup(704,704,18)
 a=noise(1);b=noise(2.4);s=noise(8);d=noise(35)
 sc=scratches(90,18)
 chips=unit((s*.44+b*.68+a*.48+d*.41-2.48)*1.6)+sc*.67
 l=3*a+3*b+2*d+s
 write('Frame',rgb(l)+[66,42,44]+rgb(chips)*[87,86,80],.4*b+.12*a+.26*s-1.6*chips,.19,119+d*8+9*a-32*chips,73+64*chips)
 brushed=noise(78,1);sc=scratches(213,23)
 light=5*a+2.6*d+4.3*b+4*s+3.5*brushed
 write('Alloy',rgb(light-52*sc)+[151,145,139],.15*a+.3*b-.72*sc+.14*brushed,.18,99+7*d+21*sc+6*a,202)
 setup(480,896,35)
 u=np.minimum(x,1-x);v=np.minimum(y,1-y)*2
 p=noise(47);grain=noise(1);k=noise(5);water=noise(5,64)
 frost=unit(.3*g(u/.021)+.4*g(v/.05)+.12*g(v/.17)+.14*g(u/.081)+.048*k+.021*grain+.05*water+.04*p)
 shade=rgb(.91+.074*p+.062*k+.032*grain+.12*y)+np.array([.0,.016,.018],'f')
 write('Pane',shade*[149,157,152]-rgb(frost)*[75,91,92],noise(3)*.51+.16*grain+.27*noise(8),.12)
 setup(768,768,92)
 a=noise(1);b=noise(2.4);s=noise(8);d=noise(35);f=noise(108);sc=scratches(340,8)
 roll=noise(4,48)
 v=s*.28+b*.24+d*.74+f*.42+.31*a+.2*roll
 rust=unit((v+.3)*5)
 sil=unit((v+1.14)*4)-rust
 l=a*7+4*b+4*s+roll*6+5*d
 c=rgb(l)+[203,180,132]-rgb(rust)*[107,131,102]-rgb(sil)*[40,50,33]
 c=tint(c,unit((v-1.03)*2),rgb(l)+[63,42,36])
 c+=rgb(sc)*[43,39,39]
 write('Rail',c,1.2*rust+1.53*sil+.3*b+.14*a-.55*sc,.28,147+24*rust+6*s,72+21*rust)
def concrete():
 setup(1728,1728,62)
 a=noise(1);b=noise(2.3);s=noise(7);d=noise(28);f=noise(98);broad=noise(272)
 pits=unit((.81*a+.68*b+.32*s-1.77)*1.1)
 stone=unit((.57*a+b+.47*d+.47*s-1.79)*1.44)
 fleck=unit((.39*a+s*.33+b-2)*1.93)
 salt=unit((.19*a+.28*s+.31*b+.58*d+.72*f+.41*broad-1.12)*1.51)
 sc=scratches(1900,11,.8)
 c=rgb(8*a+7*b+3*s+4*d+4.3*f+3*broad+7*sc)+[128,120,112]
 c+=rgb(fleck)*[50,50,46]-rgb(stone)*[40,40,36]-rgb(pits)*[37,36,32]+rgb(salt)*[32,32,31]
 c+=rgb(unit(-broad-f*.5-.3))*[-19,-19,-14]
 write('Stone',c,.32*a+.74*b+.68*s+.83*d+.7*f-1.81*pits-1.12*stone+.41*fleck,.27,153+9*a+12*d-10*stone+12*salt-25*broad)
 setup(1152,1152,117)
 a=noise(1);b=noise(2.2);r=noise(4.4);d=noise(19);f=noise(91)
 p=unit((r*.68+b*.52-.31*d+.45*a-.68)*1.52)
 stone=unit((r*.44+a*.39+b*.68-1.68)*1.44)
 l=9*a+5*b+3*r+4*d+3*f+p*23+stone*41
 write('Asphalt',rgb(l)+[70,67,65],.42*a+.71*b+.63*r+1.3*p+stone,.39,165+12*a+18*f)
def plaster():
 setup(1536,1536,311)
 a=noise(1);b=noise(2.4);s=noise(8);d=noise(35);f=noise(98);q=noise(267);dr=noise(11,153)
 holes=unit((b+.53*a+s*.48+d*.35-2.5)*1.25)
 stains=unit(.38*s+.61*d+.27*b+f*.63+.41*q+.45*dr-1.45)
 v=d*.43+f*.66+.7*q+.17*b+.15*a
 worn=unit((v-1.18)*3.2)
 c=rgb(3.55*a+3*b+1.85*s+2.2*d+3.3*f+4*q+3.2*dr)+[170,172,174]-rgb(holes)*53-rgb(stains)*[17,17,20]-rgb(worn)*[14,14,11]
 trowel=noise(105,5)
 write('Facade',c,.45*a+.61*b+.72*s+.83*d+1.1*f-1.4*holes+1.61*worn+.33*trowel,.208,193+a*8+d*3-f*7)
 setup(1152,1152,97)
 a=noise(1);b=noise(2.4);s=noise(7);d=noise(35);f=noise(98);q=noise(267);p=noise(13,85)
 sc=scratches(175,10)
 holes=unit((a*.49+b*.58+s*.31+d*.42-2.03)*1.9)
 ridge=unit(4*(.48*f+.67*d+.5*q+.19*s-.71))
 drip=unit((.48*p+.24*a+.51*s+.31*d+.56*q-1.52)*1.3)
 het=.18*a+.31*b+.4*s+.72*d+1.2*f+2*q+.31*p-.81*holes+.71*ridge+.56*drip
 c=rgb(1.7*a+1.6*b+1.37*s+2*d+1.92*f+q*2+1.81*p+3*ridge)+[219,214,199]-rgb(holes)*32-rgb(sc)*13-rgb(drip)*[9,11,14]
 write('Lime',c,het,.184,184+a*4+d*3+9*f)
 c=rgb(1.22*a+1.19*b+1.17*s+1.67*d+2*f+2*q+1.72*p-1.9*ridge)+[24,114,49]-rgb(holes)*[4,14,8]+rgb(sc)*[22,18,16]+rgb(drip)*[-3,-7,-4]
 write('Green',c,het*.93+.27*b+.24*s-.56*sc,.158,74+a*4+d*4+10*f+5*q+11*drip)
 setup(768,768,467)
 a=noise(1);b=noise(2);d=noise(48);sc=scratches(140,12)
 c=rgb(2*a+1.8*b+2*d-24*sc)+[201,200,192]
 write('Lift',c,.18*a+.23*b-.72*sc+.36*d,.156,104+a*3+d*7+33*sc,29)
if __name__=='__main__':
 args=sys.argv[1:] or ['steel','concrete','plaster','paint']
 for s in args:
  if s=='paint':
   for par in [('Stile',576,2432,52),('Leaf',1024,2432,10),('Utility',832,2048,73),('Back',768,1664,24)]:maker(*par)
  else:globals()[s]()

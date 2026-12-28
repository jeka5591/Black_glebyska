"""Generate replacement PBR maps matching surviving dimensions and colours."""
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter
import os
os.chdir(Path(__file__).parent)
def grid(W,H,seed):
 global x,y,w,h,rng
 w=W;h=H
 rng=np.random.default_rng(seed)
 y,x=np.mgrid[0:h,0:w].astype('f')
 x=(x+.5)/w;y=1.-(y+.5)/h
def rgb(v):return v[:,:,None]
def noise(k):
 return np.asarray(Image.fromarray(rng.normal(size=(max(round(h/k),2),max(round(w/k),2))).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
def save(p,a):
 Path(p).parent.mkdir(exist_ok=True,parents=True)
 Image.fromarray(np.uint8(np.clip(a,0,255))).save(p,quality=94)
def normal(p,H,k):
 b,a=np.gradient(H)
 n=np.stack((-a*k,b*k,np.ones_like(a)),2)
 save(p,127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))
def ga(v):return np.exp(-v*v)
def scratches(count,scale):
 im=Image.new('L',(w,h));d=ImageDraw.Draw(im)
 for i in range(count):
  px,py=rng.uniform(size=2)*[w,h];dX,dY=rng.normal(size=2)*[scale,.65*scale]
  d.line([(px,py),(px+.45*dX,py+.45*dY+.6*rng.normal()),(px+dX,py+dY)],fill=int(rng.uniform(35,196)),width=1)
 return np.float32(im)/255
def panel():
 grid(512,960,12)
 micro=noise(1);hammer=noise(2.2);wash=noise(24);pits=noise(6)
 dirt=np.minimum(1,np.maximum(.0,hammer*.64+micro*.58+wash*.32-1.6))
 grain=micr=5.1*micro+3.1*hammer+3.8*wash+pits*1.6
 cuts=scratches(230,19)
 chip=np.clip((.6*hammer+.38*wash+.42*micro-1.91)*2.1,0,1)
 base=np.array([55,54,49])+rgb(grain)+rgb(chip)*[62,57,51]+rgb(cuts)*[37,33,26]-rgb(dirt)*[34,35,34]
 save('comm/metal.png',base)
 normal('comm/metalN.png',.7*hammer+.25*micro-chip*.91+cuts*.7,.19)
 grid(576,256,7)
 l=noise(1)*4+noise(24)*3.3
 xx=x*w;yy=y*h
 xo=(xx+np.floor((yy+4)/8)%2*4+4)%8-4;yo=(yy+4)%8-4
 dist=np.hypot(xo,yo)
 hole=np.clip(2.93-dist,0,1)
 shade=hole*31+ga((dist-2.61)/.45)*(-yo)*3
 save('comm/grille.png',rgb(l-shade)+[43,42,38])
 normal('comm/grilleN.png',-hole+.04*l,.79)
 grid(576,768,1)
 face=Image.new('L',(w,h));d=ImageDraw.Draw(face)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',138)
 for j,c in enumerate('1234567890KC'):
  l,t,r,b=d.textbbox((0,0),c,font=font);d.text(((j%3+.5)*192-(l+r)*.5,(j//3+.5)*192-(b+t)*.5),c,font=font,fill=255)
 inset=np.float32(face.filter(ImageFilter.GaussianBlur(radius=1.5)))/255
 micro=noise(1);dirt=noise(22);chip=noise(3.2);brush=rng.normal(size=h)[:,None]
 l=3.33*brush+3.7*micro+5*chip+4.4*dirt
 col=rgb(l)+[181,174,157]
 shade=np.clip(inset-.36*np.maximum(0,(chip*.9+micro*.57-2.32))-.22*scratches(123,19),0,1)
 save('comm/caps.png',col*(1-rgb(shade))+rgb(shade)*([37,33,27]+rgb(l)*.55))
 normal('comm/capsN.png',-inset*2+.074*micro+.13*brush+.07*chip,.84)
def enamel(name,W,sz):
 grid(W,2304,57+W)
 rough=noise(1);grain=noise(2.2);lrg=noise(112);patch=noise(33)
 xx=x*sz;zz=y*2.013
 aged=np.exp(-np.minimum(np.minimum(xx,sz-xx),np.minimum(zz,2.013-zz))/.012)
 streak=np.array(Image.fromarray(rng.normal(size=(16,w//9)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
 l=1.6*rough+2.25*grain+1.81*lrg+1.4*patch+streak*1.24
 wear=ga(zz/.115)*.84+aged*.69
 if name=='left':
  spot=ga((xx-.148)/.043)*ga((zz-1.164)/.073)
  wear+=spot*1.66
  l-=4*ga((xx-.175)/.111)*ga((zz-1.398)/.185)
 else:
  spot=ga((xx-.086)/.066)*ga((zz-1.05)/.213)
  l-=6*spot;wear+=.32*spot
 nick=np.maximum(0,noise(3)*.51+noise(6)*.43+rough*.25+patch*.24+wear-2.32)*1.8
 chips=np.minimum(1,nick)
 scr=scratches(162 if W>900 else 89,24)
 l+=scr*(27+16*wear)+4*aged
 color=[73,46,41]+rgb(l)+rgb(chips)*[115,103,87]
 save('paint/'+name+'_color.jpg',color)
 save('paint/'+name+'_rough.png',112+rough*4+patch*4+streak*3-chips*27-scr*11+spot*8)
 normal('paint/'+name+'_normal.png',.26*grain+.14*rough-.93*chips-.23*scr,.207)
panel()
enamel('left',416,.35)
enamel('main',1024,.884)

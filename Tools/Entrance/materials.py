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
 base=np.array([51,57,58])+rgb(grain)+rgb(chip)*[62,57,51]+rgb(cuts)*[37,33,26]-rgb(dirt)*[34,35,34]
 save('comm/metal.png',base)
 normal('comm/metalN.png',.7*hammer+.25*micro-chip*.91+cuts*.7,.19)
 grid(576,256,7)
 l=noise(1)*4+noise(24)*3.3
 xx=x*w;yy=y*h
 xo=(xx+np.floor((yy+4)/8)%2*4+4)%8-4;yo=(yy+4)%8-4
 dist=np.hypot(xo,yo)
 hole=np.clip(2.93-dist,0,1)
 shade=hole*31+ga((dist-2.61)/.45)*(-yo)*3
 save('comm/grille.png',rgb(l-shade)+[40,46,46])
 normal('comm/grilleN.png',-hole+.04*l,.79)
 grid(576,768,1)
 face=Image.new('L',(w,h));d=ImageDraw.Draw(face)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',138)
 for j,c in enumerate('1234567890KC'):
  l,t,r,b=d.textbbox((0,0),c,font=font);d.text(((j%3+.5)*192-(l+r)*.5,(j//3+.5)*192-(b+t)*.5),c,font=font,fill=255)
 inset=np.float32(face.filter(ImageFilter.GaussianBlur(radius=1.5)))/255
 micro=noise(1);dirt=noise(22);chip=noise(3.2);brush=rng.normal(size=h)[:,None]
 l=3.33*brush+3.7*micro+5*chip+4.4*dirt
 col=rgb(l)+[181,180,167]
 shade=np.clip(inset-.36*np.maximum(0,(chip*.9+micro*.57-2.32))-.22*scratches(123,19),0,1)
 save('comm/caps.png',col*(1-rgb(shade))+rgb(shade)*([37,33,27]+rgb(l)*.55))
 normal('comm/capsN.png',-inset*2+.074*micro+.13*brush+.07*chip,.84)

if __name__=="__main__": panel()

from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(42)
def grid(W,H):
 global w,h,y,x
 w,h=W,H
 y,x=np.mgrid[0:h,0:w].astype('f')
 x=(x+.5)/w;y=(y+.5)/h
def noise(n):
 v=np.float32(rng.normal(size=(max(round(h/n),2),max(round(w/n),2))))
 return np.array(Image.fromarray(v).resize((w,h),Image.Resampling.BICUBIC))
def g(v):return np.exp(-v**2)
def rgb(a):return a[:,:,None]
def save(file,col):
 im=Image.fromarray(np.uint8(np.clip(col,0,255)))
 im.save(file,quality=94)
def mapN(n,name,k):
 ny,nx=np.gradient(n)
 N=np.stack((-nx*k,ny*k,np.ones_like(n)),2)
 save(name,127.5+127.5*N/np.linalg.norm(N,axis=2,keepdims=True))
grid(512,1024)
# Translucent glazing. Stains, lime deposits and a slight colour falloff at the lower edge.
gx=np.minimum(x,1.-x);gy=np.minimum(y,1.-y)
edge=np.minimum(gx,gy*2)
patch=noise(92);smudge=noise(26);cloud=noise(180);small=noise(4.1);grain=noise(1)
D=(.4*g(edge/.012)+.23*g(edge/.042)+.05*g(edge/.11))
D=np.clip(D*(.935+.074*smudge+.09*small+.12*grain),0,.8)
fall=np.interp(y-.012*smudge-.015*patch,[0,.23,.39,.66,.78,.92,1],[.89,1,.97,.92,.79,.43,.32])
stain=np.maximum(0,(grain*.8+small*.31+noise(17)*.68-1.6))
water=np.zeros_like(x)
for j in range(22):
 x0=rng.random();k=rng.uniform(.003,.026);r=rng.uniform(.08,.52)
 water+=rng.random()*.068*g((x-x0)/k)*g((y-.9)/r)
shade=fall*(1.-D)*(.986-.047*cloud+.034*patch+.022*smudge+.015*small+.013*grain-.127*stain-water)
glaze=rgb(shade)*[251,239,205]+rgb(y**4)*[-8,10,9]
save('opalescent.png',glaze)
mapN(.42*noise(3)+.3*noise(9)+.2*noise(1.5),'rolled.png',.138)
# Black-brown pebbled enamel shared by frame and pull hardware
grid(720,720)
grain=noise(1);hammer=noise(2.1);bloom=noise(19);wash=noise(78)
luma=grain*3.3+hammer*3.1+bloom*1.6+wash*2.1
chips=np.clip((.65*bloom+hammer*.8+grain*.45-2.67)*2,0,1)
scr=Image.new('L',(w,h));dr=ImageDraw.Draw(scr)
for j in range(46):
 X,Y=rng.uniform(0,720,2);dx,dy=rng.normal(size=2)*[12,27]
 dr.line([(X,Y),(X+dx*.6+1,Y+dy*.6),(X+dx,Y+dy)],fill=int(rng.integers(30,124)),width=1)
chips+=np.float32(scr)/255
save('oxide.jpg',[57,39,35]+rgb(luma)+rgb(chips)*[94,89,80])
save('patina.png',np.clip(116+bloom*6+grain*11+wash*8-44*chips,46,179))
mapN(hammer*.57+grain*.24-chips*1.95,'orange.png',.17)

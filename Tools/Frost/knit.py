"""Generate a tileable knit map. Knit stitches and purl channels in wool."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
nx,ny=1536,1024
rng=np.random.default_rng(9529)
def yarn(sz):
 a=blur(rng.normal(size=(ny,nx)).astype('f'),sz,mode='wrap')
 return a/a.std()
y,x=np.mgrid[0:ny,0:nx].astype('f')
u=x*48/nx+.027*yarn(6)
v=y*26/ny+.072*yarn(10)
a=(u+.5)%1-.5
d=np.abs(a)
turn=(v+2.01*d)%1
edge=np.cos(turn*np.pi*2)*.5+.5
streak=11*np.cos(2*np.pi*(turn*6+5.25*d))
k=np.cos(a*2*np.pi)*19-13*np.exp(-(a/.044)**2)+21*edge-13+6*np.cos(2*np.pi*(7*d+.73*turn))
fuzz=9*yarn(5)+12*yarn(1.05)+13*yarn(.12)+streak*.67
m=122+fuzz+k
Image.fromarray(np.uint8(np.clip(m[:,:,None]*[.96,1.04,1.205]+[2,5,10],0,255))).save('data/knit.png')

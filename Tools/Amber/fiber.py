"""Generate a tile of fine parallel streaks for the hair shader."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as soften, map_coordinates
rng=np.random.default_rng(1168)
h,w=768,2048
y,x=np.mgrid[0:h,0:w].astype('f')
t=1-y/h
def band(height,width):
 a=soften(rng.standard_normal((h,w)).astype('f'),(height,width),mode='wrap')
 return a/a.std()
n=band(87,9)
u=x+2.42*n+1.23*np.sin(.018*y+band(94,24))
k=soften(rng.standard_normal(w).astype('f'),.7,mode='wrap')
m=map_coordinates(k,[u],order=1,mode='wrap')/k.std()
streak=4*band(65,13)+8*band(79,2.4)+9*band(29,.51)+13*m+3.1*band(2,.3)
tone=np.clip(1.2*t+.091*n,0,1)**.78
p=(np.array([76,54,43])+tone[:,:,None]*[91,74,57]+streak[:,:,None]*[1,.9,.82])
Image.fromarray(np.uint8(np.clip(p,0,255))).save('data/flax.png')

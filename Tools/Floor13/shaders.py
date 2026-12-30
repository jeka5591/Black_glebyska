"""Generate the PBR material inputs. All layers are procedural, in surface space."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
import math,sys

path=Path(__file__).parent/'maps'
path.mkdir(exist_ok=True)
def surface(width,height,seed):
 global w,h,x,y,rand
 w,h=width,height
 y,x=np.mgrid[0:h,0:w].astype('f')
 x=(x+.5)/w
 y=1-(y+.5)/h
 rand=np.random.default_rng(seed)
def noise(s,t=None):
 """Smooth periodic noise. s and t are the distances between samples in texels."""
 ny=max(2,round(h/(t or s)))
 nx=max(2,round(w/s))
 r=rand.standard_normal((ny,nx),dtype='f')
 if nx==w and ny==h:return r
 # Border samples are wrapped before bicubic interpolation.
 arr=np.pad(r,2,mode='wrap')
 return np.asarray(Image.fromarray(arr).resize((w,h),Image.Resampling.BICUBIC,box=(2,2,nx+2,ny+2)))
def mask(v):return np.clip(v,0,1)
def expand(v):return v[...,None]
def ink(s):return np.frombuffer(bytes.fromhex(s),np.uint8).astype('f')
def mix(a,b,t):return a+(b-a)*expand(mask(t))
def blur(f,n):return gaussian_filter(f,n,mode='wrap')
def ga(s):return np.exp(-s*s)
def save(file,arr,q=93):
 Image.fromarray(np.uint8(np.clip(arr+.5,0,255))).save(path/(file+'.jpg'),quality=q,subsampling=0,optimize=True)
def pbr(file,value,rough,height=None,metal=0,q=93):
 """Height in texels, glTF green roughness, blue metallic, OpenGL +Y normal."""
 save(file,value,q)
 if rough is not None:
  r=np.broadcast_to(rough,(h,w))
  save(file+'M',255*np.stack((r,r,np.broadcast_to(metal,(h,w))),-1),87)
 if height is not None:
  ny,nx=np.gradient(height)
  g=np.stack((-nx,ny,np.ones_like(ny)),2)
  save(file+'N',127.5+127.5*g/np.sqrt(np.sum(g*g,axis=2,keepdims=True)),88)
 print(file,w,h,flush=True)
def layer():
 im=Image.new('L',(w,h))
 return im,ImageDraw.Draw(im)
def dings(count,length,bias=0,scatter=1,thin=1):
 im,d=layer()
 for i in range(count):
  px,py=rand.uniform(size=2)*[w,h]
  a=rand.normal(bias,scatter);r=rand.exponential(length)
  u,v=r*math.cos(a),r*math.sin(a)
  d.line([(px,py),(px+u*.48+rand.normal(0,.47),py+v*.48+rand.normal(0,.46)),(px+u,py+v)],int(rand.uniform(24,222)),thin)
 return np.float32(im)/255
def edge(dist,width=.045):
 return np.exp(-np.maximum(0,dist)/width)
def cracks(n,length):
 sheet,d=layer()
 def walk(px,py,t,total,k):
  value=int(rand.uniform(117,239))
  while total>0:
   step=rand.uniform(2,13)*k
   a=t+rand.normal(0,.43)
   ix=px+step*math.cos(a)
   iy=py+step*math.sin(a)
   d.line([(px,py),(ix,iy)],int(value*min(1,total/24)),max(1,int(rand.normal(k,.21))))
   if k>1 and rand.random()<.098:walk(ix,iy,t+rand.choice([-1,1])*rand.uniform(.55,1.3),rand.uniform(.13,.41)*total,.8)
   px,py=ix,iy
   t+=rand.normal(0,.19);total-=step
 for i in range(n):
  walk(rand.uniform(0,w),rand.uniform(0,h),rand.uniform(0,math.tau),rand.uniform(.24,1.2)*length,rand.uniform(1,2.2))
 return np.float32(sheet)/255

def floor(cross):
 """Work in metres to place old squares and patches relative to both doorways."""
 if cross:
  surface(3328,880,139)
  X=x*5.895-2.765;Y=y*1.555+4.38
  side=np.minimum(y,1-y)*1.555
  path=ga((Y-5.19)/.39)
  lines=(((X+.18)/.27)%1,((Y-4.47)/.27)%1)
  band=mask(((Y-5.3)/.4+.12))*mask((1.37-abs(X))/.15)
 else:
  surface(1280,2816,131)
  X=x*1.995-.9975;Y=y*4.38
  side=np.minimum(x,1-x)*1.995
  path=ga((X+.12)/.5)
  lines=(((X-.095)/.27)%1,((Y-4.47)/.27)%1)
  band=mask((X-.06)/.32)*mask((Y-2.96)/.36)
 grit=noise(1);fine=noise(2.4);mid=noise(11);wash=noise(91);cloud=noise(34)
 wear=mask(.35*cloud+.29*wash+.47*path+.18*mid+.065*grit)
 stain=mask(.24*cloud+noise(44)*.3-.1+.13*mid)
 gauge=mask(noise(3)*.65+noise(8)*.29+grit*.28-1.10)
 pores=mask((fine*.53+grit*.77+mid*.28-1.75)*1.8)
 stone=noise(2.8)*.76+noise(5.3)*.54
 chips=mask((abs(stone)-1.04+grit*.13)*2.65)*mask(.53+wear+.2*mid)
 gravel=mask((.7*noise(4)+.44*noise(8)+.22*mid+.22*grit-1.28)*3.1)
 chips*=1-gravel
 lip=edge(side,.021)
 grade=mask(.34+(1-path)*.15+.27*wash+.26*noise(134)+mid*.1)
 seam=0
 for a in lines:
  seam+=ga((np.minimum(a,1-a)+grit*.003+mid*.003)/.019)
 seam=mask(seam)*band*(.8+.15*mid)
 splits=cracks(18 if cross else 14,231)
 scratch=dings(940,23)
 score=ga((X+.61-.002*mid-.0006*grit)/.0025)*mask(cloud*.48+.2) if not cross else ga((X-.37-.002*mid)/.0019)*mask(.35*cloud+.26)
 n=grit*6.4+fine*4.0+mid*3.1+cloud*4.6+wash*4.4-14*grade-21*lip+7.5*wear-13*stain
 n+=chips*(np.sign(stone)*37+grit*5)-pores*51-gravel*23+gauge*29+scratch*25+seam*22-score*25
 base=ink('988f82')+expand(n)
 base+=expand(stain+grade*.7)*[4,0,-6]
 base-=expand(splits+blur(splits,2.1)*.83)*[57,56,52]
 # Old yellow paint fragments on the edges of the shared landing.
 yellow=np.zeros_like(x)
 stamps=[(-1.16,5.84,.215,.126),(-.39,5.718,.202,.192),(.47,5.766,.226,.194),(1.32,5.835,.185,.092)] if cross else [(-.102,4.076,.05,.077),(.438,4.038,.248,.197),(.797,3.717,.208,.202),(-.807,.042,.108,.073)]
 for u,v,dx,dy in stamps:
  d=np.maximum(abs(X-u+.018*(Y-v))-dx*.5,abs(Y-v-.018*(X-u))-dy*.5)
  yellow+=mask(.53-300*d+mid*.23+grit*.47)
 yellow*=mask(1.09-.38*wear-.36*gravel-.18*grit-.28*pores-.1*cloud)
 base=mix(base,ink('c99537')+expand(.52*n),yellow)
 # Blunt off-white cement repair at the end of the swing of the door.
 patch=mask((1-((X-.148)/.087)**2-((Y-4.028)/.163)**2+.13*mid+.31*cloud+.085*grit)*5) if not cross else mask(noise(29)+.45*grit-.1*mid-2.94)
 base=mix(base,ink('d4cbb6')+expand(.61*n),patch*.9)
 frost=mask((mid*.33+cloud*.47+grit*.17-1.13)*2.1)
 base+=expand(frost)*[24,24,24]
 rough=.654+.032*grit-.15*path-.026*mid+.044*wash+.088*gravel-.059*yellow-.058*chips+.076*patch
 lev=.067*grit+.076*fine+.082*mid+.23*cloud+.43*wash-.32*pores+.12*chips-.29*gravel-.51*splits+.04*gauge
 lev+=.16*yellow+.17*blur(patch,2)-.14*seam
 pbr('Gallery' if cross else 'Screed',base,rough,lev)
def plaster(kind,hexcode,width=1280,height=1280):
 surface(width,height,hashes[kind])
 grit=noise(1)
 roller=noise(2.4)
 grain=noise(5)
 cloud=noise(58)
 body=noise(163)
 ridge=noise(13,144)
 edgewear=mask((.095+.019*cloud-y)*12)
 stains=mask(.55*cloud+.19*ridge+.23*roller+.17*grain-.67+edgewear*.5)
 pores=mask((.80*grit+.44*grain+.44*roller-2.05)*2.5)
 flake=mask((.23*grit+.49*roller+.72*grain+.53*noise(11)+edgewear*.65-2.3)*3.6)
 drag=mask(noise(1,63)*.48+grain*.14-.98)
 scuff=dings(186,19,.32,1.3)
 light=grit*2.7+roller*2.2+grain*1.83+ridge*1.7+cloud*2.74+body*3.21
 if kind=='Lime':light*=.68
 light-=stains*8+pores*25+edgewear*(16+grain*4)+drag*5+flake*38+scuff*32
 base=ink(hexcode)+expand(light)+expand(stains)*[4,1,-1]
 heightmap=.034*grit+.066*roller+.051*grain+.11*ridge+.28*cloud-.31*pores-.41*flake-.11*scuff+.036*drag
 rough=.69+.057*roller+.029*cloud-.036*body-.09*ridge
 if kind=='Writing':
  base=writing(base,grit,cloud,roller)
  return pbr(kind,base,None,None, q=96)
 if kind in ('Lime','Apricot','Cement'):
  return pbr(kind,base,None,None)
 pbr(kind,base,rough,heightmap)
hashes={'Stucco':16,'Lime':14,'Apricot':13,'Cement':19,'Writing':18}
def writing(base,grit,cloud,roller):
 """Local coordinates of pale green marker and pencil on the wall under the bulb."""
 # Wall spans -1.75..0.90 horizontally and 0..2.625 vertically.
 def mark(points,width,alpha,hexcolor):
  nonlocal base
  im,d=layer()
  for pts in points:
   seq=[]
   for X,Z in pts:
    seq.append(((X+1.75)/2.65*w,(1-Z/2.625)*h))
   d.line(seq,230,width,joint='curve')
  paint=blur(np.float32(im)/255,.7)
  paint*=mask(.87+grit*.16+cloud*.109+roller*.13)
  base=mix(base,ink(hexcolor)+expand(grit*6),alpha*paint)
 # The outlines are deliberately broken where the paint has been rubbed off.
 mark([[(.24,1.51),(.278,1.573),(.305,1.645),(.337,1.648),(.361,1.566),(.381,1.54),(.29,1.53),(.213,1.54),(.232,1.48)],
       [(.245,1.72),(.285,1.66),(.38,1.56),(.511,1.414)],
       [(.339,1.43),(.381,1.52),(.438,1.623),(.485,1.74)],
       [(.592,1.491),(.537,1.584),(.603,1.677),(.667,1.571),(.617,1.493),(.58,1.479)],
       [(.716,1.68),(.71,1.535)],[(.716,1.585),(.792,1.573)],[(.796,1.702),(.781,1.484)]],7,.275,'377562')
 mark([[(.283,1.52),(.307,1.462),(.347,1.53),(.36,1.542)],[(.323,1.707),(.437,1.712)],
       [(.278,1.596),(.303,1.65),(.316,1.655)],[(.392,1.635),(.49,1.47)],[(.553,1.551),(.592,1.475)],
       [(.076,1.741),(.151,1.707),(.187,1.682)],[(.412,1.769),(.44,1.832),(.446,1.716)],
       [(.621,1.847),(.632,1.783),(.646,1.81),(.652,1.749)],[(.705,1.767),(.713,1.837)],[(.744,1.775),(.754,1.829)],
       [(.165,1.33),(.165,1.459),(.162,1.634),(.184,1.803),(.179,1.88)],[(.37,1.758),(.37,1.794),(.415,1.81)]],2,.24,'524c4a')
 mark([[(-.61,1.831),(-.459,1.813),(-.254,1.795),(-.138,1.799)],[(.01,1.561),(.065,1.578),(.08,1.557)],
       [(-.301,1.164),(-.268,1.248),(-.287,1.276)],[(-.161,1.298),(-.137,1.287)],
       [(.164,1.267),(.16,1.229),(.172,1.241),(.181,1.267),(.164,1.259),(.181,1.231)],
       [(.248,1.238),(.273,1.245),(.269,1.218)],[(.291,1.247),(.283,1.226),(.301,1.232),(.303,1.245),(.292,1.251)],
       [(.332,1.241),(.325,1.224),(.338,1.219),(.345,1.245)],[(.356,1.228),(.365,1.218),(.37,1.241)],
       [(.385,1.237),(.379,1.212),(.393,1.23),(.396,1.212)],[(.41,1.211),(.416,1.231)]],3,.57,'4c4136')
 mark([[(-.036,1.052),(-.024,1.096),(.006,1.111),(.035,1.101),(.063,1.062),(.048,1.027),(.009,1.02),(-.029,1.039),(-.037,1.064)],
       [(-.027,1.091),(.052,1.025)],[(.047,1.056),(.084,1.05)],[(.018,1.101),(.035,1.128)]],2,.47,'585049')
 return base

def architecture():
 floor(False);floor(True)
 for kind,col,n in [('Stucco','dad3c4',1536),('Writing','dad3c4',2048),('Lime','e1e1dc',1024),('Apricot','e8bfa2',1280),('Cement','918b7d',1024)]:
  plaster(kind,col,n,n)

if __name__=='__main__':architecture()

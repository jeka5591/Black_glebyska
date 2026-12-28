import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter
from PIL import Image
# Profile from the underside centre through the rim to the tip. Dimensions in mm.
profile=np.array([
 (0,8.48),(4.5,8.45),(9,8.19),(15,7.53),(20,6.12),(24,4.35),(27.3,2.52),(29.25,1.21),
 (30.4,.51),(31.6,.105),(32.4,0),(33.5,0),(34.5,.18),(35.2,.56),(35.5,1.01),
 (35.56,1.55),(35.34,2.095),(34.84,2.53),(33.8,3.04),(31.2,4.57),(27.7,7.18),(24,10.43),
 (21.5,13.50),(20.3,15.99),(20.08,17.29),(20.13,17.66),(20.07,18.16),(19.94,18.38),
 (19.9,18.60),(19.98,18.82),(20.18,19.03),(20.24,19.6),(20.15,20.36),(19.96,21.5),
 (19.18,24.38),(18.46,27.56),(18.23,31.9),(18.12,35.9),
 (18.35,44),(18.78,54),(18.94,62),(18.74,73),(18.08,83),(17.36,95),
 (17.35,105),(17.98,117),(18.26,126),(17.98,133),(17.12,139.5),
 (16.71,143.63),(16.89,145.5),(17.75,147.2),(19.03,148.66),(19.61,150.26),
 (19.68,152.6),(19.5,155.71),(19.04,159.26),(18.22,163.6),
 (16.98,168.3),(15.26,172.89),(13.17,176.37),(10.42,179.6),
 (7.12,181.85),(3.8,183.17),(1.6,183.53),(0,183.59)])
arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(profile,axis=0),axis=1))]
profile_at=CubicSpline(arc,profile,bc_type=((1,(1.,0.)),(1,(-1.,0.))))
def sat(x):return np.clip(x,0,1)
def smooth(x):
 a=sat(x);return a*a*(3-2*a)
def ga(x):return np.exp(-x*x)
def shape(U,ang,flex):
 r,s=profile_at(U).T
 s=np.maximum(s[:,None],0)
 r=r[:,None]
 a=ang[None,:]
 c,q=np.cos(a),np.sin(a)
 # short release tab on the flexible bell
 tab=ga((np.arccos(-c)/.251)**1.42)
 lip=smooth((r-28)/6.7)*(s<7)
 r=r+lip*tab*6.38
 s=s+lip*tab*1.35
 # Three softly swept moulded ribs.
 for j,z in enumerate([44,54.1,64.7]):
  delta=s-z-3.85*np.sin(1*a+.07*j)-1.3*np.cos(2*a+.13*j)
  r=r+(1.24-.104*j)*ga(delta/3.05)-.167*ga((delta-4.1)/2.75)
 # Inclined crown and shallow waist
 s=s+ga((s-149)/16.7)*smooth((s-120)/14)*smooth((183.59-s)/14)*(-4.65*c+.78*np.cos(2*a))
 r=r*(1-.056*ga((s-147)/18)*smooth((c-.33)/.59))
 # Preserve centreline arclength as curvature changes.
 K=(.00298+.00345*flex)
 length=np.maximum(s-38.,0.)
 p=length*K
 x=(1.-np.cos(p))/K
 z=np.minimum(s,38.)+np.sin(p)/K
 t=smooth((s-20)/67)*smooth((183.59-s)/18)
 x=x+r*c*np.cos(p)*(1+.018*t)
 y=r*q*(1-.025*t)
 z=z-r*c*np.sin(p)*(1+.018*t)
 return np.stack((x,y,z),axis=-1)*.001
def make(name,na,spacing):
 ns=np.maximum(1,np.ceil(np.diff(arc)/spacing).astype(int))
 # retain lip samples while avoiding unnecessary rings on the straight portions
 U=np.r_[tuple(np.linspace(x,y,n,endpoint=False) for x,y,n in zip(arc[:-1],arc[1:],ns))]
 U=np.r_[U,arc[-1]]
 if name=='Lite':
  sel=list(range(0,8,2))+list(range(8,len(U)-2))+[len(U)-1]
  U=U[sel]
 angle=np.linspace(np.pi/2,2.5*np.pi,na,endpoint=False)
 model=shape(U,angle,0)
 bend=shape(U,angle,1)
 def join(v):return np.vstack((v[0,0],v[1:-1].reshape(-1,3),v[-1,0]))
 print(name,na,len(U),join(model).min(0),join(model).max(0), np.max(abs(join(model)-join(bend))))
 np.savez(name+'.npz',base=join(model),flex=join(bend),uv=(U/arc[-1])*.994+.003,sides=na)
make('Plum',112,1.24)
make('Lite',44,3.55)
# Perceptual plum pigment gradient, measured along the meridian, moulded trim near the foot.
for W,H,n in [(512,1536,''),(256,768,'lite_')]:
 t=np.linspace(1.,0.,H);u=(t-.003)/.994*arc[-1]
 r,s=profile_at(np.clip(u,0,arc[-1])).T
 rng=np.random.default_rng(411)
 grain=rng.normal(0,1,(H,W))
 fgrain=gaussian_filter(grain,.48,mode='wrap')
 marker=smooth((u-arc[27]+.14)/.22)*smooth((arc[30]-u+.1)/.24)
 pigment=PchipInterpolator([0,5,17,25,48,107,148,174,184],[[51,25,78],[64,29,100],[74,33,117],[89,42,137],[106,53,156],[122,61,163],[137,71,172],[149,78,176],[153,81,178]])(s)
 pigment=pigment*(1-marker[:,None])+marker[:,None]*[174,115,209]
 RGB=pigment[:,None,:]+fgrain[:,:,None]*1.17
 def save(v,fn):Image.fromarray(np.uint8(np.clip(v,0,255)+.5)).save(n+fn+'.png',compress_level=6)
 save(RGB,'Plum')
 rough=.39+.02*np.cos(s*.053)-.124*marker-.075*ga((u-arc[14])/3.6)-.048*ga((s-151)/6)
 G=255*rough[:,None]+grain*4.85
 save(np.stack((G*0+255,G,G*0),-1),'Surface')
 strength=np.minimum(1,r/9)[:,None]*(1.-marker[:,None]*.75)
 dy,dx=np.gradient(fgrain)
 N=np.stack((-dx*strength*.119,dy*strength*.119,np.ones_like(dy)),axis=2)
 N=N/np.linalg.norm(N,axis=2,keepdims=True)
 save((N*.5+.5)*255,'Grain')

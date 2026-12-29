"""Circular ribbed watch cap. V stitches follow the rolled cuff and the crown."""
import numpy as np
rng=np.random.default_rng(14877)
wool=mat('Wool / slate marl','8192ad',.858,0,.26,2750,0,'data/knit.png')
tweed=mat('Wool / folded edge','8190a8',.843,0,.29,2300,0,'data/knit.png')
yarns=[mat('Yarn / pearl '+str(j),x,.822,0,.32,2540) for j,x in enumerate(('74839f','889ab9','93a4bf','a6b1c6'))]
# Radius, depth, offset, side height, extra height at the forehead, rib strength
crown=[(0,89,106,-3,1558,88,.78),(5,92,112,-4,1591,82,1),(9,93,110,-1,1621,73,1),(13,91,106,2,1652,63,1),(16,85,96,7,1679,52,1),(19,76,82,9,1702,39,1),(22,61,64,9,1724,26,.77),(24,44,46,9,1739,14,.62),(26,24,25,10,1749,5,.36),(27,12,13,11,1752,2,.19),(28,.05,.05,12,1752.1,0,0)]
cuff=[(-2.2,77,97,-7,1578,84,.34),(-1.5,79,99,-8,1563,85,.55),(-.75,84,104,-8,1556,86,.88),(0,91,112,-8,1555,86,1),(.67,94,115,-8,1559,86,1),(2,96,116,-7,1570,85,1),(5,97,116,-6,1593,82,1),(8,97,115,-4,1619,75,1),(8.64,96,115,-4,1622,75,.93),(9,93,110,-4,1624,74,.81),(9.5,87,104,-4,1619,74,.6)]
N=48
def project(table,cols,rows,dr=0):
 u,v=np.broadcast_arrays(np.asarray(cols),np.asarray(rows))
 f=np.asarray(table,float)
 w,d,offset,z,h,k=[np.interp(v,f[:,0],p)for p in f.T[1:]]
 twist=.044*np.sin((v+2)*.154)+.0031*np.sin(u*2*pi*4/N+v*.32)
 a=u*tau/N+twist
 ca,sa=np.cos(a),np.sin(a)
 rib=(np.cos(u*tau)*1.23-.13*np.cos(u*2*tau))*k
 undulation=k*(1.12*np.sin(a*7+.25*v)+.82*np.cos(5*a+.623*v)+.37*np.sin(11*a-.42*v))
 r=rib+undulation+dr
 arch=np.maximum(0,ca)**1.39+.09*np.minimum(ca,0)
 arch+=.177*np.sin(np.maximum(0,ca)*pi)**1.48*np.clip((20-v)/13,0,1)
 q=np.maximum(0,np.cos(a))
 arch-=.241*np.exp(-((q-.356)/.228)**2)*np.clip((10-v)/9,0,1)
 z=z+h*arch+np.maximum(0,ca)*k*1.72+k*(1.6*np.sin(a*3+v*.11)+1.2*np.cos(5*a+v*.3)+1.8*sa)+dr*np.clip((v-17)/10,0,1)
 return np.stack([(w+r)*sa+.032*(z-1665),offset-(d+r)*ca,z],axis=-1)
for table,m,name in [(crown,wool,'Beanie / crown'),(cuff,tweed,'Beanie / double fold')]:
 v=np.unique(np.r_[np.linspace(table[0][0],table[-1][0],59),np.asarray(table)[:,0]])
 u=np.linspace(0,N,N*8+1)
 U,V=np.meshgrid(u,v)
 pts=project(table,U,V)
 tex=np.stack([U/N,(V+2)/26],axis=-1)
 grid(name,pts,m,0,False,False,False,tex)
def strand(name,path,radii,m,sides):
 tangent=np.gradient(path,axis=1)
 def norm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),.000001)
 tangent=norm(tangent)
 z=np.clip((path[:,:,2]-1690)/60,0,1)
 hint=norm(np.stack((path[:,:,0],path[:,:,1],80*z),2))
 A=norm(np.cross(tangent,hint))
 B=norm(np.cross(tangent,A))
 phi=np.linspace(0,tau,sides,endpoint=False)[None,None,:,None]
 xyz=path[:,:,None,:]+radii[:,:,None,None]*(np.cos(phi)*A[:,:,None,:]+np.sin(phi)*B[:,:,None,:])
 ix=np.arange(np.prod(xyz.shape[:3])).reshape(xyz.shape[:3])
 polys=np.stack([ix[:,:-1],np.roll(ix[:,:-1],-1,axis=2),np.roll(ix[:,1:],-1,axis=2),ix[:,1:]],axis=-1)
 mesh(name,xyz.reshape(-1,3),polys.reshape(-1,4).tolist(),m)
# Woven columns wind into alternating loops. Each neighbouring loop overlaps
# the previous row once on the outside and once on the inside.
for table,low,hi in [(crown,6.6,26.8),(cuff,-.55,9.0)]:
 j,k=np.meshgrid(np.arange(N),np.arange(low,hi))
 c=j.ravel()[:,None]; v=k.ravel()[:,None]
 path=np.array([(-.48,.15,-1.62),(-.39,.03,-.52),(-.27,0,1.3),(-.135,.19,1.9),(-.153,.54,1.56),(-.222,.81,.56),(-.23,1.024,-1.1),(-.135,1.19,-1.4),(0,1.25,-1.55),(.135,1.19,-1.4),(.23,1.024,-1.1),(.222,.81,.56),(.153,.54,1.56),(.135,.19,1.9),(.27,0,1.3),(.39,.03,-.52),(.48,.15,-1.62)])
 U=c+path[:,0]+rng.normal(0,.013,(len(c),1))
 V=v+path[:,1]+rng.normal(0,.038,(len(c),1))
 R=(1.12 if table==crown else 1.28)*np.clip(1-(V-16)*.057,.23,1)
 Pts=project(table,U,V,R*path[:,2]*.74)
 p=rng.choice(4,len(c),p=(.31,.45,.21,.03))
 for i,yarn in enumerate(yarns):
  strand('Knit stitches',Pts[p==i],R[p==i],yarn,6)
 # Wisps along the nap, rendered only in the Blender source.
 q=rng.uniform(0,N,(7300,1)); w=rng.uniform(low,hi,(len(q),1))
 angle=rng.normal(0,1.33,(len(q),1));t=np.linspace(0,1,5)[None,:]
 U=q+t*.36*np.sin(angle);V=w+t*.63*np.cos(angle)
 lint=project(table,U,V,.72+np.sin(t*pi)*rng.uniform(.6,3.8,(len(q),1)))
 strand('Loose fibres / wool',lint,np.broadcast_to((1-.85*t)*.068,U.shape),yarns[3],3)

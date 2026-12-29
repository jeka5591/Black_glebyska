# Camera-derived surface in anatomical coordinates. Build rim, pinnae and eyelids.
from mathutils.bvhtree import BVHTree
import random
rng=random.Random(17612)
p=np.load('data/contours.npz')
V=p['v'].copy()
V[:,1]+=.21*np.exp(-((abs(V[:,0])-24)/9)**2-((V[:,1]+73)/9)**2)
# Give the columella and lateral alar cartilage separate contours.
V[[2,94,19],1]-=[.31,.44,.28]
for idx in (79,219,218,237,239):
 V[[idx,p['mirror'][idx]],2]+=.84
# Deepen the alar groove and turn the nasal septum below the tip.
for idx,up,forward in [(79,0,1.04),(237,.33,.31),(238,-.43,-.5),(239,.79,-.56),(20,1,-1.34),(60,1.33,-2.16),(75,.86,-.4),(59,.8,.44),(218,0,.7),(241,-.79,.15),(242,-.71,.32)]:
 V[[idx,p['mirror'][idx]],1]+=up
 V[[idx,p['mirror'][idx]],2]+=forward
V[[19,94,2],1]-=1.28
V[:,0]*=1-.048*np.exp(-((V[:,1]+38)/15)**2-(V[:,0]/24)**2)
# Slope the upper eyelids gently over the cornea.
for contour in p['lids']:
 for k,i in enumerate(contour):
  if 0<k<8:V[i,1]-=.915*sin(pi*k/8)
  elif k>8:V[i,1]+=.17*sin(pi*(k-8)/8)
V[:,2]+=np.exp(-((V[:,0])/15.8)**2-((V[:,1]+38)/8)**2)*.84
V[:,1]-=.69*np.exp(-((V[:,1]+68)/6)**2-((abs(V[:,0])-27)/7.6)**2)
hairline=mat('Brow hair / sable','6d4838',.72)
dust=mat('Brow hair / brown','895b40',.6)
skin=mat('Skin / cheek and nose','ce9985',.521,0,0,1710,.121,'data/cheeks.png')
skin2=mat('Skin / outer ear and neck','cd9885',.535,0,0,1850,.175)
ear=mat('Pinna / inner warmth','a15a4d',.565,0,0,1630,.12)
rimcolor=mat('Lid / waterline','a0695f',.414,0,0,0,.108)
lash=mat('Lash / root','48251f',.632)
mouth=mat('Lip / inner edge','612733',.685)
cornea=mat('Eye / patterned iris and sclera','62332a',.197,0,0,0,0,'data/iris.png')
def at(v):return P((v[0],-92-v[2],1622+v[1]))
verts=[at(v) for v in V];poly=p['faces'].tolist()
uvs=p['uv'].tolist()
edge=list(map(int,p['rim']))
# Extend from the measured outline to the occiput. Use the same winding along the shared seam.
if any((edge[0],edge[1]) in list(zip(f,f[1:]+f[:1])) for f in poly):edge.reverse()
last=edge
for k in range(1,13):
 f=k/12; angle=pi*f*.5
 following=[]
 for i in edge:
  x,y,z=verts[i]
  top=min(1.,max(0.,(z-1605)/82))
  chin=min(1.,max(0.,(1549-z)/44))
  px=x*(cos(angle)+.131*sin(2*angle))
  py=(1-sin(angle))*y+sin(angle)*72+16*sin(2*angle)*top-36*chin*sin(2*angle)
  pz=1620+(z-1620)*cos(angle)+35*top*sin(2*angle)-11*sin(2*angle)*(1-top)+chin*10*sin(2*angle)
  following.append(len(verts));verts.append(P((px,py,pz)))
  uvs.append((.017,.018))
 for j in range(len(edge)):poly.append([last[j-1],last[j],following[j],following[j-1]])
 last=following
poly.append(last)
mesh('Face / continuous shell',verts,poly,skin,3,uvs)
neckrows=[]
for z,y,r,d in [(1385,2,68,60),(1465,3,57,51),(1510,-1,50,53),(1548,-14,54,60),(1579,-16,57,61)]:
 neckrows.append([(r*cos(a),y+d*sin(a),z) for a in np.arange(64)*tau/64])
grid('Neck',neckrows,skin2,2,True,True)
tree=BVHTree.FromPolygons(verts,poly)
def trace(x,z):
 hit=tree.ray_cast(P((x,-182,z)),P((0,1,0)))[0]
 return hit if hit else P((x,-91,z))
for i,ids in enumerate(p['lids']):
 sign=(-1,1)[i]
 upper=[verts[j] for j in ids[:9]]
 lower=[verts[j] for j in ids[[0,15,14,13,12,11,10,9,8]]]
 eye_mesh=[];tex=[]
 for w in np.linspace(-.11,1.12,15):
  strip=[]
  for t in np.linspace(.001,7.999,49):
   v=cubic(lower,t).lerp(cubic(upper,t),float(w))
   v.y-=.91*sin(pi*w)*sin(t*pi/8)-.25
   strip.append(v)
   tex.append((.5+(v.x-sign*34.05-1.42)/46.65,.5+(v.z-1624.21)/22))
  eye_mesh.append(strip)
 grid('Eye / corneal arc',eye_mesh,cornea,1,False,False,sign>0,tex)
 for arc,r,m in [(upper,.64,lash),(lower,.32,rimcolor)]:
  pts=smooth(arc,5)
  tube('Lid / edge',[v-P((0,.19,0)) for v in pts],[r*(.39+.61*sin(pi*k/40)) for k in range(41)],m,False,8)
 # The upper lid curls around the outer corner and casts a shallow crease.
 tracks=smooth(upper,5)
 rows=[]
 for q in (-.021,.18,.44,.77,1.04):
  row=[]
  for i0,start in enumerate(tracks):
   ramp=sin(pi*i0/40)
   edge=trace(start.x,start.z+4.18*ramp+.29)
   v0=start.lerp(edge,q)
   v0.y-=.91*sin(q*pi)*ramp
   row.append(v0)
  rows.append(row)
 grid('Lid / fold',rows,skin2,1,False,False,sign>0)
 vv=[];ff=[]
 def hairpath(path,r,vs,fs):
  for j,point in enumerate(path):
   base=len(vs);rad=r*(1-j/(len(path)-.92))
   vs.extend([point+P((0,-rad,0)),point+P((rad,rad,0)),point+P((-rad,rad,.2*rad))])
   if j:
    for m in range(3):fs.append([base+m-3,base+(m+1)%3-3,base+(m+1)%3,base+m])
 for j in range(61):
  u=.12+6.85*j/60
  start=cubic(upper,u)
  L=rng.uniform(1.7,3.8)*(.74+.26*sin(pi*u/7))
  hairpath([start,start+P((sign*.55,-L*.61,-.3)),start+P((sign*1.52,-L,.8))],.086,vv,ff)
 mesh('Lashes',vv,ff,lash)
 for j,mm in enumerate([hairline,dust]):
  vv=[];ff=[]
  for k in range(244 if not j else 109):
   q=rng.betavariate(1.43,1.43)
   x=12.3+q*42
   z=1639.7+3.57*sin(pi*q)-6.1*q**2+rng.gauss(0,1.57)*(1.12-.46*q)
   a=trace(x*sign,z);b=trace((x+rng.uniform(1.86,5.9))*sign,z+4.8-8.1*q+rng.uniform(-1.83,1.44))
   h=(a+b)*.5-P((0,1.58,-.73))
   hairpath([a+P((0,-.55,0)),h,b+P((0,-.73,0))],rng.uniform(.064,.142),vv,ff)
  mesh('Brow / individually combed',vv,ff,mm)
 def E(x,y,z):return P((x*sign,y,z))
 ball('Auricle',E(72,-26,1596),(9.2,15.4,28.5),skin2,(.155,.044*sign,.28*sign))
 ball('Lobule',E(73,-31,1579),(8.2,10.8,11.02),skin2)
 ball('Concha',E(80,-29,1596),(3.1,10.1,17.4),ear,(.21,0,.18*sign))
 tube('Ear / helix',smooth([E(*a) for a in [(79,-35,1581),(81,-27,1579),(84,-16,1593),(83,-14,1610),(80,-22,1621),(77,-34,1620),(76,-38,1609),(79,-33,1606)]]),2.82,skin2,False,9,1)
 tube('Ear / antihelix',smooth([E(79,-33,1582),E(83,-24,1590),E(83,-25,1600),E(79,-33,1609)]),1.85,skin2,False,8,1)
 ball('Tragus',E(80,-38,1591),(4,5.8,6.2),skin2)
a=[78,191,80,81,82,13,312,311,310,415,308];b=[78,95,88,178,87,14,317,402,318,324,308]
pts=smooth([(verts[x]+verts[y])/2-P((0,.38,0)) for x,y in zip(a,b)],5)
tube('Mouth / resting line',pts,[.12+.36*(sin(pi*j/50)**.65) for j in range(51)],mouth,False,9,1)
grid('Mouth / closure',[smooth([verts[x] for x in arc]) for arc in (a,b)],mouth,1,False)

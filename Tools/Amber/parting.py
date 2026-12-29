"""Loose layered waves, combed over the wire frame. Values in millimetres."""
import random
rng=random.Random(82645)
rand=rng.uniform
def noise(n=1):return rng.gauss(0,n)
flax=mat('Hair / honey ash','aa7d57',.521,.045,.086,0,0,'data/flax.png')
nt=flax.node_tree
bs=nt.nodes.get('Principled BSDF')
bs.inputs['Specular IOR Level'].default_value=.21
bs.inputs['Anisotropic'].default_value=.473
bump=nt.nodes.new('ShaderNodeBump');bump.location=(-84,-45)
bump.inputs['Distance'].default_value=.000215
bump.inputs['Strength'].default_value=.443
nt.links.new(next(n for n in nt.nodes if n.type=='TEX_IMAGE').outputs[0],bump.inputs['Height'])
nt.links.new(bump.outputs[0],bs.inputs['Normal'])
under=mat('Hair / underlayers','785139',.623,0,.085)
filaments=[mat('Hair / filament '+str(j),hex,.551,0,.082) for j,hex in enumerate(['6a4230','916343','ac774f','b9895f','cda174','e3bb88'])]
def unit(v):
 return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),.0001)
def track(nodes,count):
 t=np.linspace(0,len(nodes)-1,count)
 c=np.asarray(nodes,float)
 i=np.minimum(len(c)-2,t.astype(int))
 u=(t-i)[:,None]
 a,b,e,d=c[np.maximum(i-1,0)],c[i],c[i+1],c[np.minimum(i+2,len(c)-1)]
 return b+.5*u*(e-a+u*(2*a-5*b+4*e-d+u*(3*b-3*e+d-a)))
def ring(center,r,d,h=0):
 return [(r*sin(a),center[0]-d*cos(a),center[1]+h*cos(a))for a in np.arange(60)*tau/60]
grid('Hair / dark roots',[ring((c,z),w,d,h)for z,c,w,d,h in [
 (1508,41,63,46,15),(1550,21,89,79,34),(1591,11,94,101,47),
 (1613,0,92,114,42),(1645,-2,91,117,15),(1689,-1,76,89,8),
 (1712,-5,57,67,0),(1728,2,23,29,0),(1731,2,3,4,0)]],under,1,True,True)
def make_batch():return [[],[],[],0]
locks=make_batch()
stems=[make_batch() for _ in filaments]
silk=[make_batch() for _ in filaments]
def add(batch,xyz,uv=None):
 n,m,_=xyz.shape
 idx=np.arange(n*m).reshape(n,m)+batch[3]
 faces=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],2)
 batch[0].append(xyz.reshape(-1,3));batch[1].append(faces.reshape(-1,4))
 if uv is not None:batch[2].append(uv.reshape(-1,2))
 batch[3]+=m*n
def emit(batch,label,m):
 if not batch[0]:return
 mesh(label,np.vstack(batch[0]),np.vstack(batch[1]).tolist(),m,uv=np.vstack(batch[2]) if batch[2] else None)
def lock(path,width,thick,kind='layer',sway=1):
 n=33 if len(path)>6 else 26
 t=np.linspace(0,1,n)[:,None]
 curve=track(path,n)
 x,y,z=curve.T
 q=np.clip((-y-86)/39,0,1)*np.clip((1698-z)/60,0,1)
 z+=q*(17.4+5.1*np.cos(x/24)+2.7*np.sin(x/12))
 # Fullness around ears, curtain curling inward near the collar
 x*=.951+.035*np.clip((z-1510)/117,0,1)
 xx=x.copy()
 x-=.075*xx*np.clip((1550-z)/55,0,1)
 y+=np.clip((-y-110)/36,0,1)*6.5
 z-=np.clip((z-1710)/20,0.,1.)*(.25+3.55*np.exp(-(x/28)**2))
 z+=np.clip((z-1710)/16,0,1)*np.exp(-(y/50)**2)*6
 z+=3.8*np.sin(x/39+1.5)*np.sin(y/36)
 x+=3.21*np.cos(y/16+1.9)*np.sin(z/22)
 tang=unit(np.gradient(curve,axis=0))
 out=unit((curve-[0,-3,1630])*[1,.74,.92*np.maximum(0,(curve[:,2].mean()-1520)/140)])
 out[:,2]=np.maximum(out[:,2],0)
 side=unit(np.cross(out,tang))
 for h in range(1,len(side)):
  cross=np.cross(tang[h],side[h-1])
  prev=np.cross(cross,tang[h])
  prev/=max(1.e-6,np.linalg.norm(prev))
  side[h]=unit(prev*.72+side[h]*.28)
 out=unit(np.cross(tang,side))
 a0=rand(-1,1)
 twist=rand(-.45,.45)+rand(-.9,.9)*np.sin(5.3*t+a0)
 C=side*np.cos(twist)+out*np.sin(twist)
 S=out*np.cos(twist)-side*np.sin(twist)
 p=rand(0,tau)
 curve=curve+sway*t*(side*2.7*np.sin(t*12+p)+1.2*out*np.cos(t*10+p))
 taper=np.interp(t,[0,.12,.32,.55,.72,.84,.92,.975,1],[.08,.67,.95,1,.75,.49,.21,.062,.002])
 width=width*.921*taper*(1+.07*np.cos(17*t+p))
 thick=thick*.88*taper*(1+.086*np.sin(21*t+p))
 A=width*C;B=thick*S
 angles=np.linspace(0,tau,15)[None,:,None]
 r=(1+.09*np.cos(5*angles+.2*np.sin(t[:,:,None]*8)+p)+.068*np.sin(3*angles+p+.8*t[:,:,None]))
 pts=curve[:,None,:]+r*(A[:,None,:]*np.cos(angles)+B[:,None,:]*np.sin(angles))
 uv=np.empty((n,15,2))
 uv[:,:,0]=rand(.012,.67)+np.linspace(0,rand(.195,.307),15)
 uv[:,:,1]=rand(.008,.21)+t*rand(.66,.775)
 add(locks,pts,uv)
 fringe=kind=='fringe'
 for j in range(49 if fringe else 28):
  thickstrand=j<(6 if fringe else 3)
  theta=rand(-.38,3.54)+rand(-.48,.48)*np.sin(rand(3,8)*t+p+noise(.88))
  bounce=rand(-.3,1.15)*np.sin(t*pi)+rand(.04,.44)*np.sin(t*11+rand(0,tau))
  lift=rand(.921,1.18)+bounce*.104
  split=rand(-8,8)*t**3+rand(-4.2,4.2)*t*np.sin(t*15+p+noise())
  offset=rand(-11,11)*t**3+rand(-2.5,6.6)*np.sin(t*3.1)
  end=rand(-7,12.7)
  if not thickstrand and j%8==0:offset+=np.sin(t*pi)*rand(3.1,10.6);end*=2
  line=curve+lift*(A*np.cos(theta)+B*np.sin(theta))+out*offset+side*split+tang*(t**4*end)+side*(.91*t*np.sin(p+theta*19+11*t))
  ix=max(0,min(5,round(noise(1.21)+(2.55 if fringe else 2.26))))
  # Retain secondary locks in game meshes. Fine wisps are render only.
  if thickstrand:
   rad=rand(.24,.79)
   phi=np.linspace(0,tau,6)[None,:,None]
   pts=line[:,None,:]+(rad*taper**.89)[:,:,None]*(C[:,None,:]*np.cos(phi)+.61*S[:,None,:]*np.sin(phi))
   add(stems[ix],pts[::2])
  else:
   rad=rand(.057,.158)
   phi=np.linspace(0,tau,4)[None,:,None]
   pts=line[:,None,:]+(rad*(.15+.85*np.sin(t*2.97+.16))**.61)[:,:,None]*(C[:,None,:]*np.cos(phi)+S[:,None,:]*np.sin(phi))
   add(silk[ix],pts)
# Back and sides. Graduated lengths curl under at the nape, the ends around
# the temples curve away from the face.
for level,n in enumerate([23,20,19]):
 for j,a in enumerate(np.linspace(1.055-.066*level,2*pi-1.08+.05*level,n)):
  a+=noise(.031)
  front=max(0,cos(a))
  b=(1 if a<pi else -1)
  wave=rand(-1,1)
  p=rand(0,tau)
  low=1482+level*38+front*84+rand(-14,18)
  q=rand(-14,14)
  def node(num,r,z,twirl=0):
   ang=a+twirl+.047*sin(num*1.72+p)
   return (sin(ang)*r+2.7*sin(p+num),-cos(ang)*r*1.075+6+2.71*cos(num*1.7+p),z+2.98*cos(ang+p+num))
  path=[node(0,5+5*level,1722+level*3),node(1,40,1720+level*4),node(2,70+level*4,1698+level*4),node(3,88+4*level,1661+level*9,wave*.085),node(4,93+level*4,1622+7*level,wave*.067),node(5,98+level*5+noise(4),.52*low+773+level*8,.048*b),node(6,102+level*6+noise(4),low+28,-wave*.145),node(7,91+q+level*9,low,-wave*.238-.14*b)]
  if level==2:
   path[5]=node(5,108,low+39,wave*.11)
   path[6]=node(6,110+noise(5),low+14,wave*.08)
   path[7]=node(7,113+q,low,-.13*b)
  lock(path,rand(14,21),rand(7.7,12.7),'back',1.65)
# The fringe is layered in discrete arcs over each lens, mostly over the
# left eyebrow. Each tuple defines four guides and a terminal flick.
for sign in [-1,1]:
 for j,guide in enumerate([
  [(4,-18,1728),(6,-63,1714),(7,-102,1682),(6,-123,1646),(11,-132,1619),(21,-135,1607),(38,-138,1603)],
  [(11,-17,1725),(20,-62,1711),(19,-103,1677),(21,-125,1645),(31,-133,1621),(51,-132,1609),(68,-126,1614)],
  [(24,1,1724),(40,-57,1707),(44,-97,1667),(52,-116,1637),(70,-117,1615),(91,-107,1609),(104,-92,1614)],
  [(30,9,1722),(56,-46,1704),(66,-76,1679),(71,-96,1643),(83,-95,1621),(107,-83,1602),(125,-64,1591)],
  [(18,1,1726),(60,-26,1708),(81,-46,1667),(88,-57,1634),(84,-65,1604),(92,-62,1570),(97,-66,1524)],
  [(15,6,1719),(57,-16,1704),(86,-25,1664),(99,-40,1620),(97,-51,1592),(104,-57,1558),(93,-61,1501)]
 ]):
  for k in range(3):
   path=np.asarray(guide,dtype=float)
   w=rand(11,17) if j<4 else rand(13,20)
   path[:,0]+=noise(3)+(k-1)*8+np.array([noise(2.1)for _ in guide])
   path[:,1]+=-3*k+6+np.array([noise(1.47)for _ in guide])
   path[:,2]+=np.linspace(0,rand(-9,8)+(sign*6 if j<4 else 0),len(guide))+np.array([noise(2.0)for _ in guide])
   path[:,0]*=sign
   lock(path,w,rand(5.2,9.3),'fringe')
 # Side-swept surface layer turning away at eye level.
 for k in range(7):
  r=k/6
  path=[
    (noise(5),rand(-11,14),1728+noise(3)),
    (sign*(8+40*r),-55+42*r,1725-7*r),
    (sign*(12+60*r),-102+58*r,1702-12*r),
    (sign*(16+68*r),-128+59*r,1660+15*r),
    (sign*(25+63*r),-139+56*r,1636+8*r),
    (sign*(42+63*r),-144+69*r,1625-10*r),
    (sign*(67+65*r),-135+76*r,1626-26*r)]
  path=np.asarray(path)+[[noise(3.2),noise(3),noise(4)]for pt in path]
  path[:,2]+=np.linspace(0,rand(-11,8),7)
  lock(path,rand(10.2,14.4),rand(5.2,8.2),'fringe',1.22)
for j in range(6):
 x=-14+5*j
 g=[(x-12,12,1722),(x-6,-37,1727),(x-12,-93,1704),(x-7,-128,1670),(x+3,-139,1642),(x+7,-140,1624),(x-9,-139,1606)]
 g=np.array(g)+[[noise(2.8),noise(2.4),noise(3.6)]for _ in g]
 g[:,2]+=np.linspace(0,rand(-9,22),7)
 lock(g,rand(6,11),rand(3,6),'fringe',1.1)
for i in range(18):
 # Airy individual tufts framing spectacles
 s=-1 if i%2==0 else 1
 v=rand(0,39)
 path=[(-12,10,1717),(s*(v-3),-62,1716),(s*(v-1),-107,1692),(s*(v+4),-132,1651),(s*(v+9),-139,1625),(s*(v+21),-140,1604),(s*(v+39),-136,1596)]
 path=np.asarray(path)+[[noise(5.2),noise(4),noise(5.7)]for pt in path]
 path[:,2]+=np.linspace(0,rand(-11,18),7)
 lock(path,rand(1.4,4.7),rand(1.16,3),'strand',1.45)
emit(locks,'Hair / ribbon clusters',flax)
for k,m in enumerate(filaments):
 emit(stems[k],'Hair / split ends',m)
 emit(silk[k],'Loose strands / fine wisps',m)

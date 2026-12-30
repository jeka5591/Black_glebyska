"""Profiles and trim. The local front of each wall and fitting faces -Y."""
def rotate_y(t):return Matrix.Rotation(t,4,'Y')
def rotate_x(t):return Matrix.Rotation(t,4,'X')
def facefloor(x1,x2,y1,y2,z,m,uv=UV):
 mesh([(x1,y1,z),(x2,y1,z),(x2,y2,z),(x1,y2,z)],[(0,1,2,3)],m,uv)
def panel(x,z,w,h,y,depth,front,side,bevel=0):
 # One solid, with a unique, un-tiled decal map over the entire front face.
 vt=rect(x,z,w,h,y+depth)+rect(x,z,w,h,y)
 mesh(vt,bridge(0)+[(4,5,6,7),(3,2,1,0)],[side]*4+[front,side],UV*2,bevel)
def spot(x,y,z,rx,rz,m,n=11,angle=0,scatter=.28):
 vt=[(x,y,z)]
 for t in circles(n):
  u=cos(t)*rx*R(1-scatter,1+scatter)
  v=sin(t)*rz*R(1-scatter,1+scatter)
  vt.append((x+cos(angle)*u-sin(angle)*v,y,z+sin(angle)*u+cos(angle)*v))
 mesh(vt,[(0,i+1,1+(i+1)%n) for i in range(n)],m)
def flake(x,y,z,rx,rz,m,n=11,angle=0,scatter=.3):
 spot(x,y,z,rx,rz,wood,n,angle,scatter)
 spot(x,y-.00038,z,rx*.74,rz*.69,m,n,angle,scatter)
def roundloop(w,h,r,n=5):
 pts=[]
 for j in range(4):
  a=(j-1)*pi/2
  X=(w*.5-r)*(1 if j in (0,1) else -1)
  Z=(h*.5-r)*(1 if j in (1,2) else -1)
  for k in range(n+1):
   t=a+pi*.5*k/n
   pts.append((X+r*cos(t),Z+r*sin(t)))
 return pts
def raised(x,z,rows,m,closed=False,cap=False,bevel=0):
 """Loop normals face outward from the centre, rows run from wall to room."""
 if closed:rows=rows+rows[:1]
 vt=[];fs=[];n=len(rows[0][1])
 for j,(y,pts) in enumerate(rows):
  vt.extend((x+u,y,z+v) for u,v in pts)
  if j:fs+=bridge((j-1)*n,n)
 if cap:fs+=[tuple(reversed(range(n))),tuple(range(len(vt)-n,len(vt)))]
 mesh(vt,fs,m,bev=bevel)
def rounded(x,y,z,w,h,d,r,m,n=4,b=.0006):
 pts=roundloop(w,h,r,n)
 raised(x,z,[(y+d*.5,pts),(y-d*.5,pts)],m,cap=True,bevel=b)
def rivet(x,y,z,r,m):
 lathe(x,z,[(y,r*.9),(y-r*.18,r),(y-r*.39,r*.88),(y-r*.49,r*.6)],m,14)
def matlying(x,y,z,w,d,tag,angle=0,thick=.006):
 with local(x,y,z,angle):
  reed=tag=='Rush';nx=9;ny=48 if reed else 11
  # The backing follows the irregular edges so it stays in contact with the floor.
  v=[];uv=[];fs=[];back=[];sid=[]
  for j in range(ny+1):
   for i in range(nx+1):
    u=i/nx; t=j/ny
    xx=(u-.5)*w+.0012*sin(t*10)+.0011*sin(t*18+u)+R(-.00065,.00065)
    yy=(t-.5)*d+.0012*sin(u*8+t*4)+.00085*sin(u*3)+R(-.00057,.00057)
    q=abs(2*t-1)**7*abs(2*u-1)**3
    lift=(.005+.005*cos(u*5+t+z*13))*q
    v.append((xx,yy,thick+lift+R(-.00039,.00039)));uv.append((u,t));back.append((xx,yy,0))
    k=j*(nx+1)+i
    if i and j:fs.append((k-nx-2,k-nx-1,k,k-1))
  count=len(v)
  boundary=list(range(nx))+[(j+1)*(nx+1)-1 for j in range(ny)]+[count-1-i for i in range(nx)]+[j*(nx+1) for j in range(ny,0,-1)]
  for i,start in enumerate(boundary):
   end=boundary[(i+1)%len(boundary)]
   sid.append((end,start,count+start,count+end))
  mesh(v+back,fs+sid,[rug[tag]]*len(fs)+[sisal if reed else rubber]*len(sid),uv*2,sm=[True]*len(fs)+[False]*len(sid))
  if reed:
   for j in range(2):
    edge=[v[j*ny*(nx+1)+i] for i in range(nx+1)]
    tube([(xx,yy,zz-.00045) for xx,yy,zz in edge],.0032,sisal,8)
   for j in range(75):
    gy=random.choice([-1,1])
    sy=gy*d*.5
    x0=R(-w*.5,w*.5)
    rod((x0,sy-gy*.001,thick*.56),(x0+R(-.0038,.0038),sy+gy*R(.002,.011),.001),random.uniform(.00033,.00098),random.choice([sisal,sisal,cotton]),4)
def casing(x,z,w,h,y,m,profile):
 ring(x,z,[(w+2*u,h+2*u,y+d) for u,d in profile],m,.00071)

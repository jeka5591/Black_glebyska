"""The entrance fits the original sill pivot and now has an interior side."""
group('01 · Threshold')
part('Frame')
ring(0,1.055,[(1.36,2.11,.105),(1.36,2.11,-.006),(1.349,2.099,-.012),(1.294,2.044,-.012),(1.288,2.038,-.007),(1.288,2.038,.106),(1.36,2.11,.106)],frame,.0012)
ring(0,1.055,[(1.31,2.06,.107),(1.309,2.06,.059),(1.252,2.004,.059),(1.252,2.004,.107),(1.31,2.06,.107)],frame,.0011)
ring(0,1.055,[(1.286,2.036,.058),(1.286,2.036,.052),(1.263,2.013,.052),(1.263,2.013,.058)],seal,.0008)
ring(0,1.055,[(1.339,2.089,-.0122),(1.337,2.087,-.0122)],black)
box((0,.027,.02),(1.33,.184,.04),roll,.003)
box((0,.037,.036),(1.283,.122,.017),frame,.0023)
for y in [-.054,-.043,-.032,-.021,.067,.078,.089,.10]:
 box((0,y,.041 if y<-.023 or y>.098 else .0455),(1.258,.0036,.003),alloy,.00075)
for x in [-.552,-.26,.24,.571]:
 rod((x,-.043,.038),(x,-.043,.044),.006,black)
# The backing strip at the latch belongs to the fixed panel.
part('Fixed')
box((-.182,.061,1.056),(.045,.018,2.009),frame,.0019)
box((-.173,.052,1.056),(.012,.006,2.004),seal,.0016)
def slab(x0,x1,m,window=None):
 z0=.046;z1=2.067;w=x1-x0;h=z1-z0;x=(x0+x1)/2;z=(z0+z1)/2
 A=rect(x,z,w-.0033,h-.0033,.052)
 B=rect(x,z,w,h,.0504)
 C=rect(x,z,w,h,.0017)
 E=rect(x,z,w-.0033,h-.0033,0)
 mesh(A+B+C+E,bridge(0)+bridge(4)+bridge(8),frame)
 for row,depth,flip in [(E,0,False),(A,.052,True)]:
  pts=row[:]
  if window:pts+=rect(*window,depth)
  fs=bridge(0) if window else [(0,1,2,3)]
  if flip:fs=[tuple(reversed(f)) for f in fs]
  mesh(pts,fs,back if flip else m,[((v[0]-x0)/w,(v[2]-z0)/h)for v in pts])
slab(-.64,-.187,stilemat)
icloc=(-.382,0,1.414)
# Small plate scar above the reader and holes where the old plate was fixed.
for x in [-.436,-.326]:
 for z in [1.633,1.715]:
  disc(x,-.00015,z,.0028,.00035,rim,14)
  disc(x,-.0005,z,.0023,.00024,gap,14)
lathe(-.296,1.006,[(0,.013),(-.003,.0154),(-.005,.014),(-.0056,.0113)],alloy,32)
disc(-.296,-.0056,1.006,.0101,.0013,rim)
disc(-.296,-.0068,1.006,.0085,.0009,alloy)
box((-.296,-.00789,1.006),(.0023,.0006,.0104),gap,.00025)
for z in [1.83,.237]:
 box((-.615,-.003,z),(.041,.007,.084),frame,.002)
 box((-.608,-.008,z+.038),(.051,.018,.012),frame,.001)
 rod((-.602,-.01,z-.029),(-.602,-.01,z+.025),.006,black)
# Stickers curl away from the enamel at their lifted corners.
def scrap(x,y,z,w,h,ang,m,wear=1,curl=.0008):
 with local(x,y,z,rot=Matrix.Rotation(ang,4,'Y')):
  vt=[];uv=[];fs=[]
  N=20
  for i in range(N+1):
   t=i/N
   for j in [0,1]:
    u=(t-.5)*w
    v=(j-.5)*h+wear*R(-.002, .002)
    v+=wear*max(0,t-.86)*R(0,h*2.7)*(1-2*j)
    vt.append((u,-curl*(.2+.22*sin(t*16.6+j)+max(0,(t-.82)*6)**3*(1+j*2)+max(0,.17-t)*7),v))
    uv.append((t,j))
   if i:fs.append((i*2-2,i*2,i*2+1,i*2-1))
  mesh(vt,fs,m,uv)
scrap(-.408,-.00084,1.854,.134,.076,.058,tag,.71,.0016)
scrap(-.374,-.00068,1.721,.053,.015,-.04,pale,1.22)
scrap(-.385,-.00156,1.727,.031,.023,-.54,pale,1.3)
# Inner side | exit button, wiring and patch plates.
with local(-.382,.052,0,pi):
 box((0,-.011,1.45),(.189,.026,.338),frame,.0062)
 box((0,-.027,1.45),(.175,.008,.319),black,.004)
 for x in [-.076,.076]:
  for z in [1.302,1.599]:screw(x,-.031,z)
 box((.008,-.007,1.85),(.018,.012,.467),frame,.0016)
 box((.025,-.009,1.048),(.094,.021,.118),seal,.0068)
 box((.025,-.02,1.048),(.086,.004,.112),black,.0031)
 for z in [.999,1.097]:screw(.025,-.024,z,.003)
 lathe(.025,1.042,[(-.021,.024),(-.026,.024),(-.028,.021),(-.029,.018)],rim)
 disc(.025,-.029,1.042,.016,.005,alloy)
 disc(.025,-.023,1.078,.0044,.003,readerled)
 box((.025,-.005,1.198),(.014,.011,.179),frame,.0013)
group('02 · Steel leaf')
hinge=(.641,-.017,.046)
part('Leaf',hinge)
gx,gz=.222,1.508
slab(-.181,.639,leafmat,(gx,gz,.232,.449))
scrap(-.066,-.00071,1.789,.13,.048,.082,printed,.71,.0017)
scrap(-.129,-.00168,1.777,.077,.034,.028,pale,1.26,.0009)
scrap(-.071,-.00065,1.739,.089,.033,.011,printed,1.9,.00087)
scrap(-.039,-.00054,1.638,.036,.004,-.126,pale,.28)
# Hinges are split into moving and fixed knuckles at the pin.
for z in [.224,1.829]:
 for k in (-1,1):
  part('Leaf' if k<0 else 'Frame')
  x=.641;y=-.017
  box((x+.017*k,-.007-(k>0)*.009,z+.032*k),(.035,.015,.059),frame,.0023)
  tube([(x,y,z+k*q)for q in [.001,.003,.057,.06,.062]],[.012,.0139,.0139,.0123,.0108],frame,24)
  tube([(x+.032*k,-.014-(k>0)*.009,z+k*q)for q in [.009,.014,.026,.04,.05]],[.0024,.003,.002,.003,.0025],rim,8)
 rod((x,y,z-.003),(x,y,z+.003),.0116,alloy,20)
 tube([(x,y,z+.062),(x,y,z+.064),(x,y,z+.065)],[.009,.008,.0065],roll,20)
# Interior closer body, fasteners, links and magnetic keeper.
part('Leaf')
with local(.417,.052,0,pi):
 box((0,-.012,1.977),(.215,.023,.078),black,.0037)
 box((0,-.034,1.977),(.198,.052,.066),frame,.006)
 box((0,-.059,1.977),(.171,.014,.055),roll,.006)
 for x in [-.094,.094]:
  for z in [1.949,2.006]:screw(x,-.023,z,.0037)
 rod((.041,-.044,2.006),(.041,-.044,2.052),.01,black)
 rod((.041,-.044,2.036),(.192,-.12,2.036),.009,roll)
 rod((.192,-.12,2.028),(.192,-.12,2.065),.011,black)
 rod((.192,-.12,2.052),(.309,-.058,2.055),.0076,roll)
 box((.309,-.056,2.055),(.066,.02,.034),black,.002)
 for x in [.291,.327]:screw(x,-.066,2.055,.004)
 box((.517,-.008,1.977),(.143,.017,.041),alloy,.004)
 for x in [.467,.561]:screw(x,-.018,1.977,.004)
part('Pull',(-.125,-.059,.899),'Leaf')
xh,zh=-.125,.899
box((xh,-.004,zh+.036),(.093,.009,.251),frame,.0027)
box((xh-.043,-.009,zh+.033),(.008,.009,.246),black,.0012)
box((xh,-.009,zh+.157),(.092,.009,.009),black,.0012)
lathe(xh,zh,[(-.008,.032),(-.011,.033),(-.015,.026),(-.019,.021),(-.024,.016),(-.043,.014),(-.049,.016),(-.052,.021)],black,40)
lathe(xh,zh,[(-.05,.021),(-.052,.028),(-.056,.032),(-.063,.033),(-.068,.032),(-.071,.029),(-.072,.022),(-.073,.009)],roll,48)
lathe(xh,zh,[(-.061,.0332),(-.062,.0334),(-.064,.0331)],alloy,40)
for z in [zh+.142,zh-.072]:
 for x in [xh-.032,xh+.032]:screw(x,-.0085,z,.0027,black)
with local(xh,.052,zh,pi):
 box((0,-.004,0),(.085,.01,.202),frame,.004)
 lathe(0,0,[(-.009,.025),(-.012,.024),(-.017,.016),(-.049,.014),(-.053,.026),(-.059,.03),(-.064,.028),(-.066,.022)],roll,32)
part('Glass',(gx,.026,gz),'Leaf')
ring(gx,gz,[(.248,.464,.002),(.248,.464,-.003),(.243,.459,-.007),(.226,.442,-.009),(.216,.432,-.004),(.216,.432,.055),(.225,.441,.06),(.246,.463,.06),(.246,.463,.05)],frame,.0013)
ring(gx,gz,[(.217,.433,.007),(.217,.433,.022),(.208,.424,.024),(.208,.424,.038),(.218,.434,.041)],seal,.0008)
flat(gx,gz,.216,.432,.026,glass,UV)
flat(gx,gz,.216,.432,.035,daylight,UV,True)
def lattice():
 lines=set()
 for j in range(-6,7):
  for i in range(-4,5):
   r=.0326;hh=.057
   cx=i*1.5*r+.002;cz=(j+(i%2)*.5)*hh+.008
   a=[(round(cx+r*cos(t),6),round(cz+hh/sqrt(3)*sin(t),6)) for t in circles(6)]
   for b,c in zip(a,a[1:]+a[:1]):lines.add(tuple(sorted((b,c))))
 for (x0,z0),(x1,z1) in sorted(lines):
  t0=0.;t1=1.
  for s,t,m in [(x0,x1,.109),(z0,z1,.217)]:
   if s==t:
    if abs(s)>m:t1=-1.
   else:
    a,b=sorted([(-m-s)/(t-s),(m-s)/(t-s)])
    t0=max(t0,a);t1=min(t1,b)
  if t0+.001>=t1:continue
  p,q=[P((gx+x0+(x1-x0)*t,.003,gz+z0+(z1-z0)*t))for t in (t0,t1)]
  u=(q-p).normalized()
  L=Matrix.Rotation(-atan2(u.z,u.x),4,'Y')
  # Stagger the three pressed ribs at a junction on both faces of the grille.
  depth=.010 if z0==z1 else (.0112 if z1>z0 else .0088)
  with local(*((p+q)*.5),rot=L):
   box((0,0,0),((q-p).length+.0022,depth,.0057),meshmetal,.00064,1)
  # Thin wire on the inner pane casts a quiet silhouette in transmitted daylight.
  d=P((0,.035,0))
  rod(p+d-u*.0004,q+d+u*.0004,.00068,meshmetal,5)
lattice()

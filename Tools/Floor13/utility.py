"""The distribution panel. Meter windows and lock aperture are holes in sheet metal."""
group('05 · Электрощит и объявления')
PANEL_X=1.329
panel_depth=-.054
def segment_display(reading,start,y,z):
 for j,digit in enumerate(reading):
  x=start+j*.0074
  for i in range(7):
   if i not in ((0,1,2,3,4,5),(1,2),(0,1,6,4,3),(0,1,6,2,3),(5,6,1,2),(0,5,6,2,3),(0,5,6,4,3,2),(0,1,2),(0,1,2,3,4,5,6),(0,1,2,3,5,6))[int(digit)]:continue
   if i in (0,3,6):
    v=[.005,-.005,0][(0,3,6).index(i)]
    flat(x,z+v,.00424,.00076,y,lcdink)
   else:
    flat(x+(.00249 if i in (1,2) else -.00249),z+(.0025 if i in (1,5) else -.0025),.00068,.00434,y,lcdink)
  if j==4:flat(x+.00362,z-.0051,.00085,.00115,y,lcdink)
def meter(x,z,number):
 name='Meter_'+str(number+1)
 part(name,(x,panel_depth,z))
 with local(x,panel_depth,z):
  casing(0,0,.089,.059,0,satin,[(.008,.003),(.008,-.002),(.006,-.003),(.001,-.003),(-.003,0),(-.003,.009)])
  for side in (-1,1):
   screw(side*.046,-.00312,.000,.00148,old)
  flat(0,0,.091,.059,.0131,pages['Meter'],UV)
  box((-.006,.012,.0146),(.062,.0015,.018),seal,.00041)
  box((-.006,.0105,.0146),(.059,.002,.0159),lcd,.00039)
  segment_display(['0134292','0048305','1429173','0502726'][number],-.029,.00903,.01444)
  disc(.025,.013,-.0125,.011,.0023,old,20)
  disc(.025,.011,-.0125,.0095,.0029,azure,20)
  disc(.004,.0129,-.002,.0028,.0032,led if number in (0,3) else off,12)
  flat(0,0,.089,.057,.0042,clear,UV)
def cover():
 part('Meters_Cover')
 xl,xr=-.458,.149
 box((-.1545,-.029,1.881),(.607,.049,.364),putty,.0028)
 box((.095,-.054,1.877),(.009,.0015,.008),rust)
 disc(.102,-.054,1.865,.013,.0011,gap)
 disc(.102,-.055,1.865,.009,.0023,iron)
 box((.102,-.0576,1.865),(.0023,.001,.012),seal)
 # Face around four small, deep windows. Use one pierced skin with continuous UVs.
 xs=[xl,-.292,-.203,-.121,-.032,xr]
 zs=[.826,1.047,1.106,1.401,1.46,1.692]
 for i,(l,r) in enumerate(zip(xs,xs[1:])):
  for j,(b,t) in enumerate(zip(zs,zs[1:])):
   if i%2==1 and j%2==1:continue
   flat((l+r)*.5,(b+t)*.5,r-l,t-b,panel_depth,putty)
 for x in (xl,xr):
  box((x,-.035,1.258),(.0028,.036,.864),putty,.00048)
 for z in (.826,1.692):
  box((-.1545,-.035,z),(.606,.036,.003),putty,.00056)
 for z in [1.01,1.428,1.89]:
  hinge(-.461,-.047,z,putty)
 for z in [1.261,1.858]:
  if z<1.6:
   lathe(.094,z,[(-.054,.013),(-.056,.014),(-.061,.0128),(-.062,.009)],iron,18)
   box((.094,-.063,z),(.006,.002,.012),seal,.00042)
 for i in range(31):
  spot(R(.087,.102),-.05472-R(0,.00031),R(1.26,1.354),R(.00041,.0017),R(.002,.011),random.choice([heel,rust,iron]),7)
 for j,z in enumerate([1.4305,1.0765]):
  for i,x in enumerate([-.2475,-.0765]):meter(x,z,2*j+i)
def lock():
 part('Board_Lock')
 x0,x1=.156,.457;z0,z1=.826,2.063
 x=.211;z=1.497;r=.016
 y=panel_depth-.001
 # Radial quads tie a real aperture to the nearest edges of a square patch.
 u=.029
 for a,b,c,d in [(x0,x-u,z0,z1),(x+u,x1,z0,z1),(x-u,x+u,z0,z-u),(x-u,x+u,z+u,z1)]:
  flat((a+b)*.5,(c+d)*.5,b-a,d-c,y,putty)
 loops=[[],[],[]]
 for t in circles(32):
  a,b=cos(t),sin(t)
  g=max(abs(a),abs(b))
  loops[0].append((u*a/g,u*b/g))
  loops[1].append((r*a,r*b))
  loops[2].append((r*a,r*b))
 raised(x,z,[(y,loops[0]),(y,loops[1]),(y+.006,loops[2])],putty)
 for a in (x0,x1):box((a,-.034,1.444),(.0024,.039,1.237),putty,.00051)
 for a in (z0,z1):box(((x0+x1)/2,-.034,a),(.304,.039,.0026),putty,.0004)
 for zz in [1.023,1.858]:hinge(.462,-.045,zz,putty)
 disc(x,-.018,z,.025,.004,gap)
 rod((x-.001,-.039,z-.028),(x+.002,-.04,z+.029),.0032,cable,10)
 # Old paint ghost, shear marks and a simple bent wire hasp beside it.
 spot(.216,y-.00073,z+.045,.045,.016,rust,21,.077,.124)
 for i in range(71):
  u=R(.163,.265);v=R(z-.031,z+.072)
  if hypot(u-x,v-z)<.017:continue
  spot(u,y-.00105-i*.000009,v,R(.0004,.005),R(.00051,.003),random.choice([rust,heel,dust,wood,old]),8,R(-.41,.4))
 for i in range(19):
  spot(R(.169,.192),y-.0019-i*.00002,z+R(.065,.098),R(.00076,.00142),R(.003,.009),iron,6,-.42)
 for a in [.142,.167]:
  rounded(a,-.060,z+.038,.013,.048,.009,.0012,old,b=.00039)
  for b in (-1,1):screw(a,-.0648,z+.038+b*.016,.0021)
 tube([(.137,-.061,1.539),(.145,-.079,1.54),(.158,-.081,1.541),(.168,-.064,1.539)],.0024,alloy,9)
 tube([(.171,-.065,1.556),(.15,-.085,1.532),(.146,-.071,1.518),(.134,-.067,1.504),(.135,-.061,1.493)],.00125,old,8)
def paper_sheet(label,x,z,w,h,depth,name,twist,seed):
 part(label,(x,depth,z))
 with local(x,depth,z,rot=rotate_y(twist)):
  nx,ny=18,21
  vt=[];fs=[];uv=[]
  for j in range(ny+1):
   for i in range(nx+1):
    u=i/nx;v=j/ny
    amount=.00048*sin((u+2*v+seed)*7)+.00031*cos(v*21+u*5)+.00072*sin(8*u+.21*seed)
    amount+=.0041*(1-v)**8+.003*(1-v)**4*(abs(u-.5)*2)**8+.003*(u*v)**9
    vt.append(((u-.5)*w,-amount,(v-.5)*h))
    uv.append((u,v))
    k=len(vt)-1
    if i*j>0:fs.append((k-nx-2,k-nx-1,k,k-1))
  mesh(vt,fs,pages[name],uv,sm=True)
  # Small folded corners, double-sided from glancing angles.
  mesh([(a,b+.0003,c) for a,b,c in vt],[tuple(reversed(f)) for f in fs],paper,uv,sm=True)
  for s in (-1,1):
   with local((w/2-.022)*s,-.004,h/2-.012,rot=rotate_y(.12*s)):
    flat(0,0,.021,.037,-.00059,tapes)
def utility():
 with local(PANEL_X,END):
  part('Board_Box')
  # Rows of filled mounting holes and plaster around the flush fit.
  box((0,.002,1.444),(.959,.025,1.276),iron,.0031)
  ring(0,1.444,[(.973,1.282,-.002),(.966,1.274,-.016),(.937,1.248,-.021),(.937,1.248,-.041)],putty,.001)
  for i in range(83):
   a=random.choice([-1,1])
   if i%2==0:x=a*R(.483,.493);z=R(.815,2.078)
   else:x=R(-.48,.48);z=1.444+a*R(.634,.654)
   spot(x,-.0008-i*.00001,z,R(.002,.016),R(.001,.009),random.choice([gypsum,cement,dust]),9,R(-.7,.7))
  for x in (-.476,.476):
   for z in [.819,2.066]:screw(x,-.0179,z,.0054)
  cover();lock()
  paper_sheet('Inspection',-.104,1.886,.273,.329,-.0587,'Inspection',.016,1)
  paper_sheet('Shift_List',-.247,1.817,.368,.249,-.0667,'Schedule',.0234,2)
  paper_sheet('Notice',.311,1.806,.216,.318,-.0585,'Notice',-.004,3)
utility()

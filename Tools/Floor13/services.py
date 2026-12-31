"""Insulated pipework, ventilation, luminaires and the refuse chute."""
group('06 · Вентиляция и трубопровод')
def ventilation():
 with local(-1.831,PASSAGE,1.796,pi):
  part('Louvre')
  for i in range(52):
   s=random.choice([-1,1])
   if i%2==0:x=s*R(.355,.382);z=R(-.353,.353)
   else:x=R(-.366,.366);z=s*R(.34,.38)
   spot(x,-.00068-i*.000009,z,R(.006,.036),R(.006,.031),random.choice([wear,wear,cement,gypsum]),13,R(-.3,.28))
  box((0,-.007,0),(.751,.018,.736),gap,.0014)
  casing(0,0,.686,.682,0,liftgrey,[(.037,-.001),(.038,-.023),(.027,-.035),(.021,-.044),(.001,-.044),(.0001,-.013)])
  for j in range(10):
   with local(0,-.036,-.311+j*.068,rot=rotate_x(-.505)):
    box((0,0,0),(.688,.008,.072),liftgrey,.0017)
    box((0,.003,-.032),(.686,.011,.0081),putty,.001)
  for s in [-1,1]:
   for dz in [-.316,.012,.316]:screw(s*.355,-.0439,dz,.0032,old)
  for i in range(62):
   spot(R(-.339,.339),-.04477-R(0,.00031),R(-.357,-.344),R(.001,.008),R(.0006,.002),random.choice([heel,putty,wear]),8)
ventilation()
def lines():
 part('UpperPipes')
 z0=2.395;yp=PASSAGE+.153
 r=.153;xe=EAST-.168
 elbow=[(xe-r+r*sin(t),yp,z0-r+r*cos(t)) for t in np.linspace(0,pi/2,17)]
 # Straight insulation runs and a tangent quarter bend into the riser.
 tube([(WEST-.016,yp,z0),(xe-r-.002,yp,z0),*elbow,(xe,yp,z0-r-.004),(xe,yp,.003)],.083,black,32)
 for j in range(28):
  x=WEST+j*.207+R(-.011,.011)
  if x>xe-r:break
  rod((x-.005,yp,z0),(x+.005,yp,z0),.0849,tar,24)
  if j%5==1:
   rod((x-.013,yp,z0),(x+.011,yp,z0),.0869,iron,32)
 for i in range(13):
  z=.065+.169*i
  rod((xe,yp,z-.006),(xe,yp,z+.006),.0848,tar,28)
 # A distinct spiral joint in the wrapped pipe just over the trimmed door.
 tube([(-.84+t*.021,yp+.0832*cos(t),z0+.0832*sin(t)) for t in np.linspace(0,10*pi,212)],.00163,tar,5)
 rod((WEST,yp+.129,z0+.087),(EAST,yp+.129,z0+.087),.035,iron,20)
 rod((WEST,yp+.069,z0+.093),(EAST,yp+.069,z0+.093),.0137,cable,16)
 rod((WEST,yp-.024,z0+.115),(EAST,yp-.024,z0+.115),.0123,old,12)
 for x in [-2.526,-1.093,.622,1.877,2.788]:
  box((x,yp+.044,2.571),(.069,.348,.052),putty,.0028)
  for off in [-.089,.091]:
   rod((x,yp+off,z0-.019),(x,yp+off,2.568),.0058,satin,10)
   rod((x,yp+off,2.506),(x,yp+off,2.531),.011,black,8)
  box((x,yp,z0-.09),(.042,.207,.01),iron,.0015)
  rod((x-.017,yp,z0),(x+.017,yp,z0),.0872,iron,28)
  rod((x-.012,yp+.129,z0+.087),(x+.012,yp+.129,z0+.087),.039,putty,22)
  for s in [-1,1]:rod((x,yp+s*.09,z0-.105),(x,yp+s*.09,z0-.087),.009,satin,6)
 for z in [.109,1.059,2.083]:
  box((xe,yp-.068,z),(.078,.149,.04),iron,.002)
  rod((xe,yp,z-.019),(xe,yp,z+.019),.089,iron,24)
  box((xe-.08,yp,z),(.041,.022,.035),black,.002)
  rivet(xe-.088,yp-.011,z,.006,old)
 rod((xe,yp,.001),(xe,yp,.031),.103,cement,24)
lines()
group('07 · Проводка и свет')
def loom():
 part('CableRoutes')
 with local(0,END):
  box((.048,-.021,2.427),(5.596,.046,.048),cable,.002)
  box((.046,-.044,2.43),(5.587,.004,.03),lime,.00094)
  for x in [-1.483,-.617,.206,1.56,2.225]:
   box((x,-.029,2.429),(.047,.048,.052),rim,.001)
  box((1.274,-.059,2.395),(.501,.124,.239),putty,.007)
  box((1.274,-.121,2.391),(.472,.009,.214),putty,.003)
  for x in [1.052,1.495]:
   for z in [2.302,2.478]:screw(x,-.1266,z,.0037)
  # Loose, sagging service loops run along the rim into the sheet metal.
  for u,v,r,dip,y,m in [(1.149,1.684,.0067,.088,-.043,cable),(1.073,1.59,.0047,.065,-.059,iron),(.948,1.493,.0058,.142,-.068,rim),(1.442,1.741,.007,.072,-.056,black),(1.355,1.027,.0048,.137,-.038,cable)]:
   tube([(u+(v-u)*t+.034*sin(t*pi),y-.021*sin(t*pi),2.356-.287*t-dip*sin(t*pi)) for t in np.linspace(0,1,25)],r,m,9)
  for i in range(3):
   tube([(.919,-.012-i*.012,2.1+.012*i),(1.286,-.03-i*.009,2.112+.01*i),(1.588,-.022-i*.016,2.087+i*.008),(1.68,-.029-i*.015,2.067)],.0046,cable,9)
  tube([(1.486,-.02,2.421),(1.61,-.025,2.368),(1.702,-.021,2.282),(1.71,-.028,2.11),(1.732,-.025,2.078)],.0053,iron,8)
  rod((.798,-.016,2.195),(.798,-.016,2.41),.0079,cable,12)
loom()
def fittings():
 part('PanelLight',(.798,END,2.191))
 with local(.798,END,2.191):
  lathe(0,0,[(0,.077),(-.012,.086),(-.053,.085),(-.062,.076)],iron,48)
  lathe(0,0,[(-.059,.075),(-.067,.073),(-.105,.068),(-.13,.052),(-.145,.033),(-.15,.011),(-.151,.002)],opal,52)
  for s in [-1,1]:
   box((s*.076,-.049,0),(.015,.048,.025),putty,.0021)
   screw(s*.076,-.073,0,.0033)
 part('HallLight')
 with local(.575,2.849,H,rot=rotate_x(pi/2)):
  rounded(0,-.024,0,.617,.189,.048,.038,liftgrey,6,.0048)
  rounded(0,-.052,0,.568,.161,.052,.045,pearl,6,.0093)
  for s in [-1,1]:
   rounded(s*.28,-.054,0,.017,.149,.049,.008,wear,4,.0021)
   screw(s*.282,-.079,0,.0035)
 box((.853,2.849,H-.005),(.286,.019,.013),cable,.0021)
 with local(.654,-.51,H,rot=rotate_x(pi/2)):
  disc(0,-.001,0,.104,.04,putty,30)
  lathe(0,0,[(-.036,.093),(-.052,.091),(-.078,.071),(-.092,.047),(-.103,.001)],pearl,32)
fittings()

group('08 · Мусоропровод')
def vertical(radius,z0,z1,m,n=48):
 rod((0,0,z0),(0,0,z1),radius,m,n)
def chute():
 with local(-.397,-1.335,0,pi):
  part('DisposalPipe')
  vertical(.238,.001,.039,cement)
  vertical(.225,.039,.068,old)
  vertical(.21,.068,.604,zinc,64)
  for t in [-.84,.34,1.14,2.733]:
   with local(a=t):
    box((0,-.2095,.336),(.018,.006,.531),zinc,.0017)
    for z in [.098,.347,.569]:rivet(0,-.2127,z,.0043,old)
    for i in range(13):
     spot(R(-.009,.009),-.2131-R(.0002,.0007),R(.087,.546),R(.00041,.002),R(.0012,.017),rust,7,R(-.08,.08))
  vertical(.217,.576,.599,fern)
  vertical(.211,.599,1.159,fern)
  vertical(.199,1.159,H+.004,lime)
  vertical(.213,1.152,1.183,fern)
  for z in (1.285,1.941,2.358):
   vertical(.203,z,z+.012,milk)
  vertical(.223,2.077,2.27,stucco)
  vertical(.227,2.08,2.114,lime)
  vertical(.223,2.533,H,wear)
  # Branch inlet with raised ribs and worn hinge knuckles.
  part('Hopper',(.0,-.334,.872))
  profile=[(-.089,.60),(-.19,.60),(-.269,.632),(-.373,.816),(-.373,.89),(-.26,1.103),(-.158,1.154),(-.089,1.151)]
  for side in (-1,1):
   pts=[(side*.161,y,z) for y,z in profile]
   mesh(pts,[tuple(range(8)) if side<0 else tuple(range(7,-1,-1))],fern)
   tube(pts[1:-1],.008,fern,12)
  vs=[(x,y,z) for x in [-.161,.161] for y,z in profile]
  mesh(vs,[(j,j+8,j+9,j+1) for j in range(len(profile)-1)],fern)
  # Trim the separate cast lid so its back edge sits inside the lip.
  with local(0,-.324,.995,rot=rotate_x(-.489)):
   rounded(0,0,0,.286,.232,.023,.013,seal)
   rounded(0,-.014,0,.28,.229,.02,.014,fern,b=.003)
   rounded(0,-.023,0,.256,.205,.013,.012,fern,b=.0031)
   tube([(-.085,-.026,-.067),(-.085,-.055,-.067),(-.071,-.065,-.067),(.072,-.065,-.067),(.085,-.055,-.067),(.085,-.026,-.067)],.009,fern,14)
   for s in [-1,1]:
    box((s*.092,-.041,-.066),(.021,.036,.027),fern,.0031)
    screw(s*.092,-.06,-.066,.0041,old)
   for j in range(46):
    spot(R(-.127,.127),-.03027-j*.000017,R(-.097,-.058),R(.00073,.004),R(.00056,.0024),random.choice([old,wear,rust]),8)
  for x in [-.103,.103]:
   rod((x-.043,-.27,1.11),(x+.043,-.27,1.11),.014,fern,14)
   rod((x-.05,-.27,1.11),(x+.05,-.27,1.11),.0079,old,10)
  box((0,-.378,.85),(.319,.021,.046),fern,.0051)
  for j in range(15):
   spot(R(-.145,.145),-.3894-R(0,.0006),R(.833,.865),R(.002,.011),R(.0004,.0025),random.choice([old,rust,satin]),7)
 part('Broom')
 rod((-.082,-1.563,.065),(.051,-1.667,1.426),.0123,iron,14)
 rod((.039,-1.658,1.316),(.052,-1.668,1.433),.014,black,14)
 box((-.08,-1.568,.083),(.248,.063,.041),wood,.004)
 for j in range(33):
  xx=R(-.199,.035)
  rod((xx,-1.563,.078),(xx+R(-.015,.015),-1.566+R(-.032,.032),.002),.008,black,6)
 # Only the back and the visible side bay were in the footage.
 part('Service_Box')
 blue=mat('Тускло-синяя эмаль','486467',.58,.22)
 with local(.497,SOUTH,1.026,pi):
  box((0,-.065,0),(.71,.134,.828),blue,.006)
  box((0,-.136,0),(.681,.022,.79),putty,.004)
  box((0,-.15,-.239),(.67,.009,.29),blue,.003)
  disc(.29,-.146,0,.018,.012,iron,12)
  for i in range(6):box((-.202,-.153,.219+i*.016),(.163,.008,.006),darktrim,.00082)
chute()

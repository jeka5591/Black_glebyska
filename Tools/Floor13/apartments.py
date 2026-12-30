"""Four distinct flat doors. The two moulded steel doors face each other at the west corner."""
group('04 · Квартиры')
def archloop(w,h,rise):
 # Straight sides, flat base and shallow radius arch.
 pts=[(-w/2,-h/2),(w/2,-h/2)]
 for i in range(25):
  a=pi*i/24
  pts.append((.5*w*cos(a),h*.5-rise+rise*sin(a)))
 return pts
def flute(x,z,w,h,m,arch=0):
 rows=[]
 for t,d in [(0,0),(.002,.003),(.006,.004),(.012,.009),(.017,.0105),(.022,.007),(.025,.003),(.029,.002)]:
  pts=archloop(w-2*t,h-2*t,arch-t*.5) if arch else roundloop(w-2*t,h-2*t,max(.002,.014-t*.33),3)
  rows.append((-.063-d,pts))
 raised(x,z,rows,m,closed=True,bevel=.00056)
def deadbolt(x,z,m):
 lathe(x,z,[(-.065,.033),(-.069,.034),(-.074,.031),(-.075,.029)],m,36)
 disc(x,-.075,z,.021,.0012,iron)
 disc(x,-.076,z,.016,.0018,old)
 box((x,-.0782,z),(.004,.0013,.017),gap,.0005)
def spyhole(x,z,m):
 lathe(x,z,[(-.065,.014),(-.069,.015),(-.071,.0135),(-.072,.0098)],m,32)
 disc(x,-.072,z,.0089,.001,seal)
 disc(x,-.073,z,.0066,.0012,clear,20)
 rivet(x-.0016,-.07428,z+.0032,.0014,alloy)
def number48():
 # Approximation of the tiny two-figure brass number in the far shot.
 with local(0,-.069,1.636):
  tube([(-.016,0,-.021),(-.016,0,.022),(-.038,0,-.005),(-.01,0,-.005)],.0024,gold,9)
  for a in [-.016,-.026]:rod((a,0,-.02),(-.009,0,-.02),.0014,gold)
  for side,r in [(1,.0097),(-1,.0113)]:
   tube([(.0155+cos(t)*r,0,side*(r-.00025)+sin(t)*r) for t in circles(24)+[0]],.00236,gold,10,False)
def apartment(label,placement,m,hand,style,width=.877):
 with local(*placement):
  part(label+'_Casing')
  box((0,-.015,1.034),(width+.093,.046,2.067),seal,.0031)
  for side in (-1,1):
   x=side*(width/2+.033)
   box((x,-.032,1.031),(.056,.076,2.068),m,.0045)
   box((x+side*.022,-.033,1.043),(.043,.085,2.086),m,.0028)
   box((x+side*.0175,-.076,1.034),(.0078,.009,2.067),m,.00194)
   box((x-side*.023,-.067,1.016),(.008,.015,2.019),m,.0023)
   if side!=hand:
    for z in [.196,1.029,1.872]:hinge(x-side*.026,-.074,z,m)
  box((0,-.033,2.05),(width+.131,.081,.067),m,.0038)
  box((0,-.074,2.058),(width+.096,.009,.009),m,.00195)
  box((0,-.053,.014),(width+.022,.096,.027),iron,.002)
  box((0,-.056,.026),(width+.006,.062,.007),old if style==3 else m,.001)
  # Surface-mounted bell with the thin cord visible over the jamb.
  if style!=3:
   xbell=hand*(width/2+.096)
   bellz=1.383+.015*style
   rounded(xbell,-.012,bellz,.041,.067,.024,.004,rim if style==1 else iron)
   disc(xbell,-.023,bellz,.0124,.007,old)
   disc(xbell,-.03,bellz,.009,.0033,cable if style==1 else black)
   for plus in [-1,1]:screw(xbell,-.024,bellz+plus*.022,.00169)
   tube([(xbell,-.005,bellz+.028),(xbell,-.006,2.088),(xbell-hand*.047,-.007,2.125),(xbell-hand*.204,-.005,2.127),(xbell-hand*.207,-.005,2.567)],.0038,cable,8)
   for z in [1.579,1.908,2.081]:
    box((xbell,-.0076,z),(.015,.006,.0074),rim,.0014)
  part(label,(-hand*width*.5,-.07,0))
  box((0,-.052,1.026),(width,.028,1.99),m,.0056,3)
  if style in (0,1,2):
   casing(0,1.028,width-.042,1.941,-.066,m,[(.01,0),(.009,-.003),(.005,-.004),(.002,-.004),(-.003,0)])
  if style==0:
   for s in (-1,1):
    flute(s*.145,1.702,.259,.301,m)
    flute(s*.174,.333,.149,.275,m)
   flute(0,1.054,.348,1.239,m,.23)
   flute(0,1.019,.271,1.091,m,.189)
   for s in (-1,1):
    flute(.226*s,1.035,.081,.878,m)
   flute(0,.302,.173,.221,m)
  elif style==1:
   flute(0,1.059,.555,1.597,m,.399)
   flute(0,1.038,.452,1.451,m,.314)
   flute(0,.988,.296,1.223,m,.239)
   for s in (-1,1):flute(s*.257,1.689,.126,.203,m,.059)
  elif style==2:
   for j in range(5):flute(-.01,1.76-j*.357,.63,.283,m)
  else:number48()
  if style!=3:spyhole(0,1.507 if style!=1 else 1.418,brass if style==1 else alloy)
  hx=hand*(width/2-.078);hz=1.027 if style!=2 else .988
  hardware=[old,bronze,alloy,brass][style]
  if style!=2:
   rounded(hx,-.070,hz-.052,.048,.253,.011,.0056,hardware)
   for z in (hz+.058,hz-.159):screw(hx,-.0755,z,.0026,old)
   disc(hx,-.0755,hz-.089,.0124,.002,brass if style!=2 else old)
   box((hx,-.078,hz-.09),(.0045,.0013,.014),gap,.0005)
  else:deadbolt(hx,hz-.116,hardware)
  if style!=3:deadbolt(hx,hz+.206,hardware)
  lever(hx,-.076,hz,-hand,hardware)
  for i in range(13):
   spot(R(-.38,.38),-.06678-R(0,.00027),R(.049,.164),R(.00072,.0076),R(.00031,.00105),random.choice([heel,wood,old]),6,R(-.12,.135))
apartment('West_Embossed',(WEST,CROSS,0,pi/2),wine,-1,0)
apartment('West_Arch',(-2.093,END,0,0),wine,1,1,.856)
apartment('East_Dark',(2.432,END,0,0),iron,-1,2,.872)
apartment('East_Veneer',(EAST,CROSS,0,-pi/2),walnut,1,3,.89)
part('West_Rugs')
matlying(-2.277,5.113,.0002,.923,1.333,'Persia',.007,.006)
matlying(-2.406,4.994,.0068,.727,.512,'Ocean',1.567,.009)
matlying(-1.961,5.592,.0069,.793,.49,'Emerald',-.016,.008)
part('East_Rugs')
matlying(2.211,5.679,.0053,.784,.433,'Charcoal',.009,.006)
matlying(2.527,5.638,.012,.48,.393,'Felt',-.006,.006)
matlying(2.869,5.121,.0053,.536,.34,'Felt',1.576,.008)
# Slender white stand in the corner, just visible beyond both west mats.
part('CornerStand',(-2.625,5.783,0))
with local(-2.625,5.783):
 rod((0,0,.013),(0,0,.321),.0097,cable)
 rod((0,0,.019),(0,0,.088),.0144,black)
 for q in range(4):
  with local(a=q*pi*.5+.32):
   tube([(0,0,.113),(.028,0,.035),(.064,0,.015)],.006,rim,10)
 for dz in [0,.061]:
  rod((0,0,.269+dz),(0,0,.276+dz),.057,rim,24)
 rod((0,0,.271),(0,0,.336),.049,wear,20)
 for q in range(6):
  with local(a=q*math.tau/6):
   rod((.038,0,.328),(.053,0,.39+R(-.024,.035)),.0024,wood,6)

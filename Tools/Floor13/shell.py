"""One continuous T-shaped landing. The service vestibule stops at the filmed alcove."""
group('01 · Стены и пол')
part('Slab')
block(-W,W,SOUTH,PASSAGE,-.166,-.006,cement)
block(WEST,EAST,PASSAGE,END,-.166,-.006,cement)
facefloor(-W,W,0,PASSAGE,0,screed)
facefloor(WEST,EAST,PASSAGE,END,0,gallery)
facefloor(-W,W,SOUTH,0,0,paving,None)
part('Linoleum')
# Thin, slightly worn covering near the east door.
box(((1.53+EAST)*.5,CROSS,.0025),(EAST-1.53,END-PASSAGE,.005),lino,.0013)
box((1.528,CROSS,.0028),(.0061,END-PASSAGE,.0056),wood,.0014)
# Raised seam, shifted centre strip and matt paint chips at skirting level.
def footing(a,b,base=0):
 if b-a<.014:return
 block(a,b,-.0125,.001,base,base+.070,trim,.0016)
 box(((a+b)*.5,-.011,base+.068),(b-a,.009,.009),trim,.002)
 box(((a+b)*.5,-.013,base+.009),(b-a,.011,.016),trim,.0016)
 for i in range(round(22*(b-a))):
  x=R(a+.005,b-.005);z=R(.007,.062)
  r=min(x-a,b-x,R(.002,.021))
  spot(x,-.0132-i*.000002,z,max(.001,r),R(.0006,.0048),random.choice([heel,wood,ply,heel,dust]),8,R(-.16,.19))
def pier(a,b,m,z1=-.016,z2=H,depth=PERIMETER):
 if b>a:block(a,b,0,depth,z1,z2,m)
def crackled(a,b,count):
 for j in range(count):
  x=R(a+.03,b-.03);z=R(.067,.465)
  spot(x,-R(.00038,.00074),z,R(.001,.018),R(.00056,.0028),random.choice([wear,dust,heel]),7,R(-.43,.44))
part('LiftShaftWall')
with local(-W,0,0,pi/2):
 start=0
 for _,axis,width in LIFTS:
  a=axis-width*.5-.147;b=axis+width*.5+.147
  pier(start,a,warm);pier(a,b,warm,2.218,H)
  crackled(start,a,12)
  start=b
 pier(start,VEST+.005,warm)
 for i in range(10):
  spot(R(3.128,3.257),-.0007,R(.66,1.98),R(.0005,.003),R(.001,.029),wear)
part('HallReturn')
with local(W,0,0,-pi/2):
 pier(-VEST,.002,lime)
 footing(-VEST,-.022)
 crackled(-VEST,-.025,122)
 for j in range(4):
  spot(-2.51+j*.003,-.00066-.00013*j,.942+j*.004,.007,.048,wear,12,-.1)
part('GlazedOpening')
with local(0,VEST):
 pier(-W,-.802,lime,depth=PASSAGE-VEST)
 pier(.331,W,lime,depth=PASSAGE-VEST)
 pier(-.802,.331,lime,2.141,depth=PASSAGE-VEST)
 box((-.24,.087,2.345),(1.205,.178,.017),lime,.002)
 # Scraped top edge, between the hydrant jamb and the partition.
 for p in range(14):
  spot(R(-.978,-.839),-.00073-.00006*p,R(2.212,2.239),R(.008,.04),R(.002,.012),cement,10)
part('ServiceOpening')
with local(0,0,0,pi):
 pier(-W,-.795,stucco);pier(.687,W,stucco)
 pier(-.795,.687,stucco,2.110,H)
part('ServiceNook')
with local(0,SOUTH,0,pi):
 pier(-W,W,stucco)
 footing(-W,W)
 # Plaster missing at the base of the disposal pipe, with a second skim coat.
 for i in range(9):
  spot(-.74+.095*i,-.0007-i*.000137,.503+.024*i,R(.10,.29),R(.184,.241),cement,27,.02,.15)
with local(-W,0,0,pi/2):
 pier(SOUTH,-.153,lime)
 footing(SOUTH,-.158)
 spot(-1.249,-.0008,.566,.433,.237,cement,25,-.031,.15)
with local(W,0,0,-pi/2):
 pier(.157,-SOUTH,stucco)
 footing(.16,-SOUTH)
part('GalleryWalls')
with local(0,END):
 pier(WEST,-1.75,stucco)
 panel((.9-1.75)*.5,H*.5,2.65,H,0,PERIMETER,writing,stucco)
 pier(.90,EAST,stucco)
 footing(WEST,-2.62);footing(-1.602,1.929);footing(2.954,EAST)
 crackled(-1.68,1.88,74)
 for j in range(7):
  spot(R(-1.53,-1.024),-.00073,R(.845,1.12),R(.009,.058),R(.001,.004),wear,6,R(-.31,-.18))
 for xp,span in ((-.411,.317),(.216,.331),(.793,.221)):
  for k in range(28):
   spot(xp+R(-span,span),-.0138-R(0,.00048),R(.012,.065),R(.002,.032),R(.001,.009),random.choice([dust,cement,heel,ply]),9)
with local(0,PASSAGE,0,pi):
 pier(-EAST,-W,stucco,depth=PASSAGE-VEST)
 pier(W,-WEST,stucco,depth=PASSAGE-VEST)
 footing(-EAST,-.361);footing(.852,-WEST)
 crackled(.92,2.688,43)
with local(WEST,CROSS,0,pi/2):
 pier(-.7775,.7775,stucco)
 footing(-.7775,-.532);footing(.532,.7775)
 spot(-.541,-.00093,1.278,.088,.089,cement,17,.034,.22)
 spot(-.573,-.00073,1.244,.086,.055,cement,12,.17,.22)
 spot(.62,-.00064,.176,.094,.121,cement,18)
with local(EAST,CROSS,0,-pi/2):
 pier(-.7775,.7775,warm)
 footing(-.7775,-.513);footing(.534,.7775)
part('Ceiling')
# A rectangular vertical access opening is visible above the service door.
hx0,hx1,hy0,hy1=-.321,.449,.286,1.197
block(-W,W,SOUTH,hy0,H,H+.134,lime)
block(-W,W,hy1,PASSAGE,H,H+.134,lime)
block(-W,hx0,hy0,hy1,H,H+.134,lime)
block(hx1,W,hy0,hy1,H,H+.134,lime)
block(WEST,EAST,PASSAGE,END,H,H+.135,lime)
# Several narrow prefabricated joints and whitewashed bulkheads.
for yj,sz in [(1.592,.071),(3.904,.034)]:
 box((0,yj,H-sz*.5),(1.997,.186,sz+.002),lime,.0028)
 box((0,yj-.101,H-.001),(1.99,.008,.003),wear,.001)
box(((WEST+EAST)*.5,END-.05,H-.036),(EAST-WEST,.104,.074),lime,.0025)
for u in [EAST-.049,WEST+.049]:
 box((u,CROSS,H-.038),(.10,1.566,.08),lime,.002)
part('RoofHatch',((hx0+hx1)/2,(hy0+hy1)/2,H))
for a,b in [(hx0-.082,hx0),(hx1,hx1+.082)]:
 block(a,b,hy0,hy1,H+.134,H+.816,cement)
for a,b in [(hy0-.082,hy0),(hy1,hy1+.082)]:
 block(hx0-.082,hx1+.082,a,b,H+.134,H+.815,cement)
for x0 in [hx0,hx1]:
 box((x0,.7415,H+.623),(.068,.92,.107),wear,.004)
for y0 in [hy0,hy1]:
 box((.064,y0,H+.624),(.716,.076,.109),wear,.003)
box((.064,.7415,H+.753),(.864,1.004,.089),iron,.005)
box((.064,.7415,H+.687),(.704,.821,.025),black,.002)
# Spalling continues around the underside and across the arris of the concrete.
with local(0,0,H,rot=rotate_x(pi/2)):
 for j in range(122):
  xx=random.choice([hx0,hx1]) if j%2 else R(hx0,hx1)
  yy=R(hy0,hy1) if j%2 else random.choice([hy0,hy1])
  spot(xx,-.00095-.000008*j,yy,R(.003,.023),R(.002,.012),random.choice([wear,gypsum,cement,dust]),10,R(-1.53,1.52))
 for a,b,r in [(-.39,.169,.012),(-.249,.121,.011),(.098,.129,.019),(.276,.086,.014),(.409,.199,.006),(.172,.159,.008)]:
  spot(a,-.0012,b,r*1.7,r*1.49,cement)
  disc(a,-.00145,b,r,.0018,gap,9)

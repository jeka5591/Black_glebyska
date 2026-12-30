"""Painted timber door assemblies and the tall flush fire cabinet."""
group('03 · Пожарный шкаф и двери')
def hinge(x,y,z,m):
 for dz,h,r in [(-.039,.078,.0089),(.0398,.078,.0084),(.0003,.003,.0098),(.076,.007,.009),(-.077,.005,.0096)]:
  rod((x,y,z+dz-h*.5),(x,y,z+dz+h*.5),r,m,16)
def hydrant():
 with local(-W,3.669,0,pi/2):
  part('Hydrant_Frame')
  box((0,-.002,1.126),(.829,.042,2.253),chestnut,.0035)
  box((0,-.023,1.119),(.744,.014,2.158),darktrim,.002)
  casing(0,1.124,.735,2.132,0,chestnut,[(.049,-.003),(.049,-.033),(.044,-.036),(.026,-.036),(.021,-.039),(.007,-.039),(.003,-.032),(0,-.03)])
  for s in (-1,1):
   for j in range(27):
    x=R(.38,.409)*s;z=R(.052,2.1)
    if j%5==1:z=R(.084,.383)
    flake(x,-.03975-j*.000021,z,R(.001,.0047),R(.00094,.016),random.choice([dust,ply,wear]),7,.08)
  for level in (.251,1.934):hinge(.362,-.046,level,chestnut)
  part('Hydrant_PK13',(.361,-.042,0))
  panel(0,1.124,.728,2.121,-.044,.012,marked,chestnut,.0019)
  for i in range(86):
   xx=R(-.358,.353);z=R(.078,2.17)
   if i<49:z=R(.072,.61)
   if i<20:xx=R(-.365,-.319)
   if abs(xx)<.23 and 1.048<z<1.764:continue
   flake(xx,-.04475-R(0,.00032),z,R(.00083,.0061),R(.00065,.0094),random.choice([dust,ply,wear]),7,R(-1.3,1.4))
  for j in range(8):
   xx=-.363+R(.001,.019);zz=R(.098,1.9)
   flake(xx,-.04571-j*.00003,zz,R(.0025,.0044),R(.018,.056),dust,12,R(-.052,.051))
  # Lower rail has lost paint down to wood.
  for i in range(44):
   spot(R(-.386,.382),-.04017-R(0,.00067),R(.015,.0518),R(.002,.014),R(.00052,.0031),random.choice([dust,ply,wear]),7)
hydrant()
def jamb(a,b,top,depth):
 for side,offset in [(-1,a),(1,b)]:
  mid=offset+side*.022
  box((mid,depth*.5,top*.5),(.058,depth+.029,top),chestnut,.0042)
  box((mid+side*.015,-.015,top*.499),(.066,.025,top-.004),chestnut,.0045)
  box((mid+side*.024,depth+.008,top*.499),(.085,.021,top-.004),chestnut,.0042)
  for j in range(71):
   x=mid+side*R(-.014,.042)
   z=R(.018,top-.012)
   if j<17:z=R(.015,.35)
   flake(x,-.02837-j*.000008,z,R(.0007,.0039),R(.0015,.012),random.choice([dust,wear,ply]),7,R(-.1,.1))
 box(((a+b)*.5,depth*.5,top+.033),(b-a+.13,depth+.055,.079),chestnut,.0048)
 box(((a+b)*.5,-.025,top+.012),(b-a+.065,.016,.027),chestnut,.003)
def leaf(width,zlow,ztop,left,right,bottom,top,pane,thick=.045):
 # x runs from zero to the full width of the moving leaf. No fill behind the glazing.
 x=(left+right)*.5
 z=(bottom+top)*.5
 w=right-left;h=top-bottom
 block(0,width,-thick/2,thick/2,zlow,bottom,chestnut,.0027,3)
 block(0,width,-thick/2,thick/2,top,ztop,chestnut,.0027,3)
 block(0,left,-thick/2,thick/2,bottom,top,chestnut,.002)
 block(right,width,-thick/2,thick/2,bottom,top,chestnut,.002)
 for side in (-1,1):
  with local(x,0,z,0 if side==-1 else pi):
   casing(0,0,w,h,0,chestnut,[(.018,-.016),(.016,-.026),(.008,-.029),(.002,-.027),(-.010,-.014),(-.01,-.003)])
   ring(0,0,[(w-.018,h-.018,-.004),(w-.026,h-.026,-.0028),(w-.026,h-.026,-.00165)],darktrim)
   flat(0,0,w-.018,h-.018,-.00154,pane,UV)
   for a in range(9):
    for s in (-1,1):rivet(s*(w/2+.011),-.0287,(-.454+a*.1135)*h,.00166,wood)
 for i in range(62):
  X=R(.007,width-.007);Z=R(zlow+.009,bottom-.006)
  if i%2==1:X=random.choice([R(.007,left*.72),R(right+.024,width-.012)]);Z=R(bottom+.026,top-.026)
  flake(X,-thick/2-.00071-i*.000008,Z,R(.00059,.0031),R(.00078,.0051),random.choice([ply,wear,dust]),7,R(-.7,.7))
def apartment_gate():
 with local(0,VEST):
  part('Gallery_Casing')
  jamb(-.794,.325,2.09,PASSAGE-VEST)
  for z in [.217,1.853]:hinge(.294,-.038,z,old)
  # The leaf has swung past 90°, with the empty spindle plate by the return.
  with local(.295,-.038,0,-.91):
   part('GalleryDoor',(0,0,0))
   width=1.069
   leaf(width,.018,2.081,.105,.951,.34,1.917,matte)
   for s in [-1,1]:
    with local(.528,0,0,0 if s<0 else pi):
     for i in range(11):
      z=.372+i*.0422+.00246*i*i
      flat(0,z,.82,.0076+.0013*(10-i),-.00275,glassline,UV)
     rounded(.482 if s<0 else -.482,-.0249,1.028,.051,.157,.005,.004,wear)
     for z,r in [(1.076,.0075),(1.003,.0064),(.963,.0018),(1.093,.0016)]:
      disc(.482 if s<0 else -.482,-.0273,z,r,.00097,gap,14)
   for i in range(15):
    spot(width-R(.002,.014),-.02371,i*.018+.62,R(.001,.004),R(.001,.007),ply,7)
apartment_gate()

def lever(x,y,z,side,m):
 # Tapered and slightly drooping cast grip on a two-screw rose.
 with local(x,y,z):
  lathe(0,0,[(.001,.0324),(-.0028,.0333),(-.0052,.031),(-.006,.028)],m,40)
  lathe(0,0,[(-.006,.0178),(-.0095,.017),(-.012,.0135),(-.023,.0108),(-.045,.0115),(-.052,.008)],m,28)
  for s in (-1,1):screw(0,-.006,z*0+s*.0234,.00286,satin)
  tube([(0,-.037,0),(side*.004,-.046,-.002),(side*.014,-.052,-.005),
        (side*.064,-.056,-.015),(side*.117,-.057,-.028),(side*.131,-.057,-.033),(side*.136,-.056,-.034)],
       [.008,.0117,.0107,.0094,.0076,.0051,.002],m,16)
def service_gate():
 with local(0,0,0,pi):
  part('Service_Casing')
  jamb(-.785,.681,2.079,PERIMETER)
  box((-.548,.004,1.04),(.456,.064,2.066),chestnut,.0046,3)
  for x in [-.749,-.349]:
   box((x,-.021,1.032),(.043,.032,2.054),chestnut,.004)
  box((-.544,-.025,.105),(.392,.018,.133),chestnut,.003)
  box((-.311,-.026,1.036),(.029,.031,2.068),chestnut,.002)
  part('Service_Stops')
  for x in [-.305,.671]:
   box((x,.048,1.044),(.033,.023,2.064),chestnut,.0019)
  box((.189,.048,2.068),(.986,.024,.021),chestnut,.0019)
  for z in [.208,1.84]:hinge(-.295,-.048,z,iron)
  # Long, flaked scratches in the gloss on the latch jamb.
  for j in range(34):
   x=R(.689,.735)
   flake(x,-.02896-j*.000045,R(.709,1.4),R(.00047,.0033),R(.012,.139),random.choice([ply,dust,wood]),12,R(-.023,.026))
  box((-.308,-.046,2.101),(.102,.039,.025),black,.002)
  with local(-.295,-.046):
   part('ServiceDoor')
   with local(0,.026):
    leaf(.963,.017,2.064,.351,.609,.302,1.839,clear,.048)
    for i in range(63):
     flake(R(.68,.95),-.0257-i*.000021,R(.752,1.185),R(.00061,.0035),R(.0009,.0062),random.choice([dust,ply,wear]),8)
    for j in range(8):
     flake(R(.935,.957),-.0274-.000035*j,R(.639,1.255),R(.0007,.00171),R(.017,.094),ply,9,.015)
    for s in [-1,1]:
     with local(.885,0,1.026,0 if s<0 else pi):
      rounded(0,-.026,-.058,.039,.164,.004,.004,wear)
      for z in [-.119,-.047,-.075]:
       disc(0,-.028,z,.0068 if z<-.06 else .004,.0024,seal,16)
       if z<-.061:box((0,-.030,z-.005),(.007,.0015,.018),seal,.0006)
      for z in [-.133,-.061]:screw(.001,-.029,z,.0022,old)
      for j in range(15):
       spot(R(-.016,.016),-.0287-j*.000023,R(-.137,-.047),R(.001,.002),R(.001,.006),random.choice([wood,ply,old]),8)
      lever(0,-.0285,0,s,alloy)
    # Surface door closer case, pin, slotted arm and knuckle.
    box((.131,-.049,1.97),(.207,.054,.047),closer,.005,3)
    for x in (.035,.227):
     screw(x,-.076,1.971,.0036)
    rod((.079,-.055,1.969),(.079,-.055,2.031),.0113,black,16)
    rod((.079,-.055,2.023),(.451,-.157,2.027),.0102,closer,8)
    rod((.451,-.157,2.029),(.451,-.157,2.065),.0114,old,18)
    rod((.451,-.157,2.059),(-.022,-.032,2.097),.0084,black,10)
    rivet(.449,-.166,2.047,.0054,old)
service_gate()

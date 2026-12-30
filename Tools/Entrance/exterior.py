"""Recessed three-door porch, with broken riser corners and faded steelwork."""
group('10 · Porch')
part('Shelter')
chalking=mat('Primer | patch','9d9c97',.9)
plinth=mat('Portland | patch','79736b',.86)
tarnish=mat('Hard scale','594436',.89,.1)
white=mat('Older white paint','dcd9ce',.48,.06)
chalk=mat('Chalk and render','d9d4c7',.96)
faded=mat('Rain washed mortar','887f72',.83)
railcap=mat('Worn rail cap','53403c',.48,.58)
# Left return, three carefully stepped reveals and the beam carrying the canopy.
block(-1.095,-.794,-1.82,.448,-.91,2.638,plaster,.011)
block(-.795,-.685,-.099,.248,-.062,2.445,plaster,.003)
block(.685,1.171,-.126,.249,-.1,2.55,plaster,.006)
block(1.989,2.157,-.181,.27,-.071,2.448,plaster,.004)
block(2.962,3.223,-.13,.37,-.12,2.55,plaster,.007)
block(-.807,.696,-.109,.247,2.109,2.545,plaster,.005)
block(1.154,2.998,-.129,.38,2.026,2.56,plaster,.005)
block(-1.22,3.504,-2.163,.578,2.49,2.782,plaster,.012)
block(-1.23,3.506,-2.17,-2.135,2.746,2.862,roll,.004)
block(-1.184,3.398,-1.968,-1.771,2.325,2.526,plaster,.008)
for x in [-.871,3.285]:
 box((x,-1.846,1.043),(.251,.302,2.851),plaster,.009)
# Open side light on the right, with a glimpse of the blue adjoining façade.
block(3.128,3.402,-1.861,.318,-.902,.713,plaster,.011)
block(3.116,3.42,-1.868,.324,.697,.725,chalking,.004)
block(3.1,3.412,-1.971,.318,2.269,2.541,plaster,.01)
block(3.093,3.404,-.425,.316,.644,2.37,plaster,.009)
block(-1.064,3.411,-1.865,.129,-.906,-.031,cement,.006)
# Slight irregularity and hand-laid joints on the apron.
for i,(l,r) in enumerate([(-1.061,.61),(.612,1.947),(1.949,3.407)]):
 block(l,r,-1.886,.03,-.125,-.0006*i,cement,.004)
# The top nosing shares the same chipped edge as the lower treads.
part('Courtyard')
blue=mat('Faded blue | facade','498fc0',.79)
sky=mat('Grey glass | yard','788490',.22,.47)
bluestone=mat('Shadow blue | joints','41637b',.79)
block(3.21,6.401,.41,.534,-1.,3.45,blue,.005)
block(3.205,6.406,-1.195,.491,2.073,2.305,white,.005)
block(-2.87,-1.091,-.04,.412,-1,3.54,plaster,.008)
box((4.92,.351,-.473),(3.46,.156,.86),plaster,.005)
box((4.92,.22,2.191),(3.46,.39,.272),white,.008)
for x in [3.759,5.75]:
 box((x,.327,1.137),(1.12,.15,1.741),bluestone,.013)
 box((x,.253,1.137),(1.076,.071,1.708),white,.008)
 for s in [-1,1]:
  for t in [-1,1]:
   box((x+s*.248,.211,1.137+t*.408),(.456,.036,.752),sky,.006)
   box((x+s*.248,.217,1.137+t*.408),(.483,.022,.78),seal,.004)
 box((x,.196,.269),(1.194,.266,.033),white,.005)
 box((x,.151,1.137),(.064,.112,1.685),white,.004)
 box((x,.157,1.137),(1.074,.095,.074),white,.004)
 for s in [-1,1]:
  box((x+s*.512,.167,1.137),(.041,.114,1.705),white,.0034)
for x in [4.51,4.71]:
 box((x,.292,.997),(.063,.242,2.113),bluestone,.003)
# Small surface repairs follow the top of the left wall.
# Paint chips on the same piece of metal or plaster must not share pixels.
# Work in the local plane so that rotated components have independent wear.
wear_bounds=defaultdict(list)
def dab(x,y,z,w,h,m,axis='xz',n=19):
 pts=[]
 for t in circles(n):
  l=R(.75,1.21)
  a=w*l*cos(t)*.5;b=h*l*sin(t)*.5
  pt=(x+a,y,z+b) if axis=='xz' else (x+a,y+b,z)
  pts.append(pt)
 # Consume all the random samples even when rejecting a mark. This keeps the
 # positions of the other hand-placed features stable between exports.
 bounds=wear_bounds[(T.copy().freeze(),axis)]
 u,v,d=(x,z,y) if axis=='xz' else (x,y,z)
 for a,b,depth,r,s in bounds:
  if abs(depth-d)<.00045 and abs(a-u)<.61*(w+r) and abs(b-v)<.61*(h+s):return
 bounds.append((u,v,d,w,h))
 mesh(pts+[tuple([x,y,z])],[(n,i,(i+1)%n)for i in range(n)],m)
part('Repairs')
with local(-.7934,0,0,pi/2):
 for u,z,w,h,d in [(-1.15,1.51,.316,.43,.0003),(-.78,1.556,.208,.509,.0009),(-.94,1.407,.176,.261,.0015)]:
  dab(u,-d-R(0,.0001),z,w,h,chalking)
 for i in range(28):
  dab(R(-1.67,-.64),-.0022,R(1.26,1.87),R(.003,.051),R(.009,.058),chalking,n=8)
for i in range(47):
 x=R(-.566,.64);y=R(-.18,-.034)
 dab(x,y,.00045,R(.004,.045),R(.004,.015),plinth,'xy',8)
# Surface conduit, clips and a dark rectangular canopy fixture above the entry bay.
part('Conduit')
cable=mat('Surface cable','49443d',.54,.12)
pts=[(-.78,-.127,2.319),(.29,-.127,2.328),(.62,-.13,2.321),(.67,-.148,2.316),(.83,-.148,2.293),(1.14,-.143,2.302),(1.7,-.145,2.262),(1.939,-.143,2.282),(2.061,-.148,2.267),(2.062,-.148,2.112),(2.06,-.194,2.012),(2.06,-.194,1.389)]
tube(pts,.0078,cable,10)
for x,z in [(-.304,2.322),(.47,2.32),(.89,2.293),(1.47,2.277),(1.916,2.28)]:
 box((x,-.138,z),(.021,.036,.046),alloy,.002)
 screw(x,-.157,z+.013,.0034)
box((.347,-.34,2.463),(.312,.169,.065),black,.014,3)
box((.347,-.34,2.42),(.291,.147,.039),roll,.014,3)
for i in range(6):
 box((.222+i*.049,-.34,2.421),(.006,.159,.05),black,.0016)
tube([(.346,-.358,2.457),(.346,-.191,2.462),(.346,-.139,2.432),(.346,-.128,2.327)],.0072,cable)
group('11 · Auxiliary doors')
part('SideDoors')
# Middle utility door with lower horizontal louvres.
for x,w,m in [(1.58,.82,posters),(2.559,.809,service)]:
 box((x,.06,1.01),(w+.019,.107,2.03),gap,.004)
 box((x,.015,1.013),(w-.031,.043,2.004),frame,.0025)
 ring(x,1.013,[(w+.009,2.044,.03),(w+.009,2.044,-.039),(w-.045,1.988,-.039),(w-.045,1.988,-.006)],frame,.002)
 flat(x,1.013,w-.058,1.976,-.00678,m,UV)
 for z in [.314,1.741]:
  rod((x+w/2-.022,-.042,z-.058),(x+w/2-.022,-.042,z+.058),.011,frame,18)
  rod((x+w/2-.022,-.042,z-.005),(x+w/2-.022,-.042,z+.005),.0115,alloy,18)
box((1.58,-.011,.805),(.418,.013,.712),frame,.003)
box((1.58,-.018,.805),(.382,.009,.685),black,.003)
for i in range(20):
 with local(1.58,-.026,.48+.0342*i,rot=Matrix.Rotation(.277,4,'X')):
  box((0,0,0),(.38,.022,.0324),frame,.003)
for x in [1.378,1.781]:
 for z in [.468,1.14]:screw(x,-.018,z,.0037,black)
for i in range(51):
 x=R(1.342,1.817);z=R(1.273,1.655)
 scrap(x,-.0083,z,R(.008,.066),R(.006,.053),R(-.32,.32),random.choice([printed,pale,chalking]),1.2,R(.0005,.0029))
for x,z in [(1.702,1.276),(1.493,1.232),(1.369,1.365)]:
 scrap(x,-.0087,z,.028,.102,R(-.16,.16),printed,1.43,.0043)
# Second access reader in the narrow pier.
part('SideReader',(2.084,-.182,1.307))
box((2.08,-.199,1.307),(.124,.041,.161),alloy,.006)
box((2.08,-.222,1.307),(.105,.014,.141),black,.005)
for x in [2.029,2.131]:
 for z in [1.242,1.373]:screw(x,-.22,z,.0036)
disc(2.097,-.231,1.296,.027,.006,readerled,32)
disc(2.097,-.237,1.296,.023,.0023,seal,32)
box((2.222,-.016,1.127),(.058,.024,.153),frame,.0035)
disc(2.222,-.029,1.123,.013,.031,black)
disc(2.222,-.059,1.123,.026,.015,roll,26)
for i in range(9):dab(R(2.38,2.662),-.0073,R(.28,.477),R(.001,.004),R(.003,.015),chalking,n=6)
group('12 · Stair')
part('Flight')
# Six rises, five exposed treads and the edge of the landing.
zbase=-.90;runstep=.339;top=-1.944
block(-2.1,5.98,-7.579,.436,zbase-.208,zbase,tarmac,.002)
block(-1.136,-.663,-3.955,-1.859,zbase-.118,-.048,plaster,.012)
block(-1.167,-.64,-3.917,-1.846,-.1,.022,cement,.013)
block(-1.203,-.657,-4.971,-3.902,zbase-.145,zbase+.33,plaster,.015)
block(-1.196,-.645,-4.979,-3.898,zbase+.302,zbase+.359,cement,.009)
block(3.391,3.595,-3.751,-1.758,zbase-.06,-.339,plaster,.008)
def course(x0,x1,y,z):
 count=42
 line=[]
 # The roughened nosing is modelled in section rather than a single uniform bevel.
 chips=[(R(.05,.95),R(.012,.036),R(.004,.023))for i in range(4)]
 for i in range(count+1):
  t=i/count;u=x0+(x1-x0)*t
  b=sum(c*exp(-((t-a)/r)**2) for a,r,c in chips)
  d=b+R(-.0013,.0013)
  line.append([(u,y+.005,z-.15),(u,y+.004,z-.046),(u,y-.012+d*.7,z-.037),(u,y-.016+d,z-.007-b*.35),(u,y-.012+d,z-.0018-b*.27),(u,y+.022+d,z+R(-.0009,.0009)),(u,y+(runstep+.003 if z<0 else .094),z+(.0009 if z<0 else -.0034)),(u,y+(runstep+.003 if z<0 else .094),z-.15)])
 v=sum(line,[]);f=[];m=[]
 for i in range(count):
  for j in range(8):
   a=i*8+j;b=i*8+(j+1)%8
   f.append((a,a+8,b+8,b))
   m.append(cement if j!=3 else faded)
 f.extend([tuple(range(8)),tuple(range(count*8+7,count*8-1,-1))])
 m.extend([cement,cement])
 mesh(v,f,m)
for i in range(0,6):
 y=top-runstep*i;z=-.15*i
 for a,b in [(-.657,.723),(.726,2.03),(2.034,3.409)]:
  course(a,b,y,z)
# Rust-stained channel rails for stroller wheels at the right side.
part('Channels')
ang=atan2(.15,runstep)
chan=mat('Corroded channel','895c45',.65,.43)
for x in [2.515,3.102]:
 with local(x,top+.036,.032,rot=Matrix.Rotation(ang,4,'X')):
  length=2.225
  box((0,-length*.5,0),(.148,length,.014),chan,.0026)
  box((0,-length*.5,.0076),(.094,length-.008,.002),tarnish,.00061)
  for n in range(96):dab(R(-.058,.061),R(-length+.015,-.015),.009,R(.0005,.007),R(.003,.051),random.choice([rim,rust,tarnish]),'xy',6)
  for s in [-1,1]:
   box((s*.072,-length*.5,.018),(.009,length,.044),chan,.0017)
   box((s*.072,-length*.5,.04),(.008,length,.0022),rail,.0005)
  for j in [0,2,4,5]:
   rod((0,-.077-j*.369,.008),(0,-.077-j*.369,.013),.009,black,6)
 box((x,top+.086,.015),(.145,.121,.026),chan,.003)
part('Handrail')
# Sections in angle iron. The horizontal members turn over at the landing.
for i in range(6):
 y=top+.251 if i==0 else top-.018-.393*(i-1)
 z=.923-.15/runstep*max(top-y,0)
 low=.021 if y>-3.923 else -.65
 box((-.688,y,(z+low)*.5),(.018,.021,z-low),rail,.002)
 box((-.688,y,low+.0031),(.073,.051,.006),rust,.002)
 for dx in [-.026,.026]:
  rod((-.688+dx,y,low+.006),(-.688+dx,y,low+.011),.0059,railcap,6)
def cornerRail(z,r,m):
 pts=[(-.793,-1.194,z),(-.694,-1.432,z),(-.688,-1.62,z),(-.688,top+.018,z),(-.688,top-.051,z-.021),(-.688,top-1.583,z-.695),(-.688,top-1.645,z-.708),(-.688,top-1.717,z-.708)]
 tube(pts,r,m,16)
 rod((-.798,-1.195,z),(-.779,-1.198,z),r*1.52,alloy,20)
cornerRail(.932,.0184,railcap);cornerRail(.548,.0099,rail)
tube([(-.688,-3.655,.224),(-.687,-3.711,.223),(-.688,-3.771,.189),(-.688,-3.811,.118),(-.688,-3.841,.021)],.014,railcap)
rod((-.684,-3.374,.284),(-.945,-3.282,.022),.0094,rail)
# Render crumbs collect in sheltered corners and around the feet of the balustrade.
part('Grit')
for j in range(510):
 i=random.randrange(7)
 x=R(-.615,3.352)
 if R(0,1)<.47:x=-.643+abs(random.gauss(0,.162))
 if i==0:
  y=R(top+.044,-.071);z=-.0006*int(x>.611)-.0006*int(x>1.948)
 elif i==6:
  y=R(-4.091,-3.647);z=zbase
 else:y=top-i*runstep+R(.035,.31);z=-i*.15+.001
 rad=R(.002,.012);h=R(.0005,.004)
 if i==6 and j%5==1:rad*=2;h*=2
 pts=[(x+cos(t)*rad*R(.7,1.24),y+sin(t)*rad*R(.51,1.39),z+R(-.001,.00075))for t in circles(5)]+[(x,y,z+h)]
 mesh(pts,[(k,(k+1)%5,5)for k in range(5)],random.choice([pale,chalk,plinth,faded,chalking]))

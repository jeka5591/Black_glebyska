"""Entry tunnel, tiled lift hall, two lift portals and the door on the opposite wall."""
W=.9975
END=6.038
H=2.625
STRIPE=1.504
Z0=.053
lc1,lc2=3.639,5.344
group('20 · Lobby')
part('Floor')
grout=mat('Cement joints','675443',.76)
tilemat=mat('Ochre ceramic | floor','a77951',.44,0,'Tile')
tileedge=mat('Exposed biscuit','754d35',.66)
skirt=mat('Dark skirting','372922',.55,.07,'Frame',1.22)
patch=mat('Cement repair','907e70',.68,0,'Repair',normal=.82)
fracture=mat('Broken glaze | clay','a37a53',.76)
darkbed=mat('Exposed setting bed','493726',.88)
tile_rng=random.Random(741)
bad_corners={(4,34):(.038,1),(6,34):(.032,2),(7,35):(.034,0),(6,35):(.026,1),
 (8,32):(.021,3),(10,32):(.025,2),(11,33):(.035,0),(12,36):(.043,2),
 (12,37):(.023,1),(13,36):(.026,3),(3,35):(.027,1),(4,36):(.025,0),
 (2,31):(.023,2),(7,28):(.021,1),(9,40):(.035,3),(9,39):(.03,0),
 (8,39):(.027,1),(8,40):(.022,2),(3,49):(.04,1),(4,49):(.029,0),
 (11,51):(.031,1),(9,13):(.024,3),(10,8):(.023,2)}
stain=mat('Aged grout','544235',.81)
greeny=mat('Touch-up paint','297338',.49)
flaking=mat('Primer under green','9f9e77',.79)
chalkline=mat('Faint stripe','acba95',.5)
darkgreen=mat('Darker paint | return','17492e',.42)
block(-1.3,1.3,.037,END+.07,-.19,-.0031,grout)
def cornergrid(x,y,w,d,k,level):
 return [(x+u*(w*.5-k),y+v*(d*.5-k),level) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
def tile(i,j):
 step=.105
 x=-W+step*(i+.5);y=Z0+step*(j+.5)
 if j<14 and abs(x)>.79:return
 if (i<=2 and 32<=j<36)or(i==3 and 32<=j<35)or(i==0 and 30<=j<38):return
 w,d=[step-R(.0006,.0023)for k in range(2)]
 a=R(-.00044,.00044)
 slope=R(-.0004,.0004)
 damage=bad_corners.get((i,j))
 if not damage and tile_rng.random()<(.087 if 2<i<15 and 26<j<42 else .042):
  damage=(tile_rng.uniform(.007,.017),tile_rng.randrange(4))
 if damage:
  # Replace a right angle with an actual, uneven fracture. Two bevels expose
  # first the warm tile body and then the dark bedding below the missing piece.
  cut,k=damage
  a-=tile_rng.uniform(.00025,.0013)
  slope+=tile_rng.uniform(-.0014,.0014)
  corners=cornergrid(x,y,w,d,0,a)
  corners=corners[k:]+corners[:k]
  o,adj,_,prev=map(P,corners)
  u=(prev-o).normalized()
  v=(adj-o).normalized()
  depth=cut*tile_rng.uniform(.66,1.3)
  raw=[o+u*cut,o+u*(cut*.73)+v*(depth*.22),o+u*(cut*.54)+v*(depth*.63),o+u*(cut*.24)+v*(depth*.69),o+v*depth]
  rim=raw+list(map(P,corners[1:]))
  n=len(rim)
  vt=[]
  for t in range(3):
   for j0,pt in enumerate(rim):
    c=P((x,y,a))
    dent=.0014 if 0<=j0<=4 else 0
    z=[-.005,-.001-dent*.64,0][t]
    step_in=[0,.0001,.0014+dent*tile_rng.uniform(.1,2.1)][t]
    q=pt+(c-pt).normalized()*step_in
    vt.append((q.x,q.y,a+z+slope*(q.y-y)/step))
  f=bridge(0,n)+bridge(n,n)+[tuple(range(2*n,3*n))]
  materials=[tileedge]*n+[fracture]*4+[tilemat]*(n-4)+[tilemat]
  uv=[((u+W)/(19*step),(v-Z0)/(57*step)) for u,v,z in vt]
  mesh(vt,f,materials,uv)
  pts=[o]+raw
  mesh([(u,v,-.00285)for u,v,z in pts],[(0,t+1,t)for t in range(1,len(raw))],darkbed)
  return
 plane=cornergrid(x,y,w,d,0,a-.0042)
 e=cornergrid(x,y,w,d,0,a-.001)
 top=cornergrid(x,y,w,d,.00125,a)
 # Each tile has a tiny cant and a worn arris along the outside edge.
 f=bridge(0)+bridge(4)+[(8,9,10,11)]
 vt=plane+e+top
 vt=[(u,v,z+slope*(v-y)/step)for u,v,z in vt]
 uv=[((u+W)/(19*step),(v-Z0)/(57*step)) for u,v,z in vt]
 mesh(vt,f,[tileedge]*4+[tilemat]*5,uv)
for j in range(57):
 for i in range(19):tile(i,j)
# Hand-trowelled, stepped cement repair next to the first lift sill.
def repair_slab(x0,x1,y0,y1):
 pts=[(-W+.105*i,Z0+.105*j,-.00056)for i,j in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
 mesh(pts,[(0,1,2,3)],patch,[((u+W)/.42,(v-Z0-3.15)/.84) for u,v,z in pts])
repair_slab(0,1,30,38)
repair_slab(1,3,32,36)
repair_slab(3,4,32,35)
for start,end,j in [(0,1,30),(1,4,32),(3,4,35),(1,3,36),(0,1,38)]:
 pts=[(-W+.105*(start+(end-start)*k/24),Z0+.105*j+tile_rng.uniform(-.0022,.0022),-.00038)for k in range(25)]
 tube(pts,.0017,grout,4)
for i,start,end in [(1,30,32),(4,32,35),(3,35,36),(1,36,38)]:
 pts=[(-W+.105*i+tile_rng.uniform(-.0024,.0024),Z0+.105*(start+(end-start)*k/24),-.00035)for k in range(25)]
 tube(pts,.0019,grout,4)
for i in range(120):
 x=R(-W+.006,-W+.3);y=R(3.43,3.795)
 dab(x,y,-.00004,R(.0005,.007),R(.0005,.005),random.choice([faded,plinth,grout]),'xy',6)
for i in range(76):
 x=R(-.86,.89);y=R(1.81,5.952)
 if random.random()>.39:x=random.choice([-1,1])*R(.884,.97)
 dab(x,y,.00089,R(.002,.012),R(.003,.019),random.choice([grout,stain,tileedge]),'xy',6)
for x,y in [(-.288,3.757),(-.266,3.792),(-.128,3.451),(.203,4.542),(.051,4.542),(.672,3.018)]:
 dab(x,y,.00098,.022,.018,stain,'xy',10)
for x,y in [(-.213,3.204),(-.379,3.798),(.272,5.331)]:
 pts=[(x,y,.001)]
 for j in range(9):pts.append((pts[-1][0]+R(-.026,.018),pts[-1][1]+R(.009,.028),.00087))
 tube(pts,.00084,stain,4)
part('InteriorWalls')
def paintwall(a,b,base=0,top=H,d=.17,foot=True,face=green):
 if top>STRIPE:block(a,b,0,d,max(STRIPE,base),top,lime,.0016)
 if base<STRIPE:
  block(a,b,-.0007,d,base,min(STRIPE,top),face,.0011)
  # Raised strips stop short of the end face, especially on the entrance posts.
  if top>STRIPE:
   block(a+.0015,b-.0015,-.0019,.004,STRIPE-.012,STRIPE-.008,greeny,.00062)
   block(a+.0015,b-.0015,-.00165,.004,STRIPE+.002,STRIPE+.007,chalkline,.0004)
  if foot and base<.05:
   block(a+.0015,b-.0015,-.018,.004,-.007,.056,skirt,.0032)
   block(a+.0015,b-.0015,-.016,-.001,.053,.062,black,.0023)
def wallwear(a,b,salt=1):
 for j in range(int(18*(b-a)*salt)):
  x=R(a+.005,b-.005);z=R(.061,.25) if random.random()<.58 else R(.08,1.43)
  width=R(.002,.024)
  dab(x,-.00127,z,width,R(.003,.013),random.choice([greeny,flaking,greeny]),n=8)
 for j in range(int(8*(b-a))):
  x=R(a+.035,b-.035);z=R(.083,1.335)
  tube([(x-.021,-.00132,z-.001),(x,-.00144,z),(x+R(.012,.036),-.00129,z+.003)],R(.00053,.001),greeny,4)
# Inner reveal around the metal entrance.
with local(0,.255,0,pi):
 paintwall(-.765,-.678,d=.145)
 paintwall(.678,.765,d=.145)
 paintwall(-.678,.678,2.104,d=.145)
for s in [-1,1]:
 with local(.68*s,.103,0,-s*pi/2):
  paintwall(min(0,-s*.162),max(0,-s*.162),d=.071)
 with local(.761*s,0,0,-s*pi/2):
  a,b=sorted([-.26*s,-1.62*s])
  paintwall(a,b,d=.278)
  wallwear(a,b,.72)
 with local(0,1.621,0,pi):
  a,b=sorted([-.755*s,-1.027*s])
  paintwall(a,b,d=.189)
 for y in [.382,1.422]:
  with local(.718*s,-.001,0,-s*pi/2):
   a,b=sorted([-y*s,-(y+.087)*s])
   paintwall(a,b,d=.104)
block(-1.2,1.201,.239,END+.15,H,H+.167,lime,.004)
for y,z,d in [(.325,2.22,.184),(1.44,2.278,.206),(1.835,2.401,.186)]:
 box((0,y,(H+z)/2),(2.02,d,H-z+.01),lime,.0051)
with local(0,END):
 paintwall(-W-.103,W+.103,face=darkgreen)
 box((0,-.021,.031),(2.044,.012,.056),darkgreen,.004)
 wallwear(-.92,.93,.6)
with local(-W,0,0,pi/2):
 for a,b in [(1.601,lc1-.527),(lc1+.527,lc2-.527),(lc2+.527,END+.011)]:
  paintwall(a,b,d=.09);wallwear(a,b,.61)
 for L in (lc1,lc2):paintwall(L-.527,L+.527,2.228,d=.09)
 for x,z,w,h in [(4.655,.823,.029,.019),(4.686,.827,.017,.022),(4.603,.305,.037,.005)]:
  dab(x,-.00163,z,w,h,flaking)
with local(W,0,0,-pi/2):
 paintwall(-END,-2.726);paintwall(-1.898,-1.601);paintwall(-2.726,-1.898,2.053)
 wallwear(-5.964,-2.756,1.61)
 block(-5.99,-5.431,-.023,-.01,.001,.054,chalking,.002)
part('SideDoor',(W,2.312,0))
with local(W,2.312,0,-pi/2):
 box((0,.091,1.027),(.87,.098,2.067),seal,.003)
 ring(0,1.04,[(.952,2.138,.108),(.952,2.138,-.036),(.946,2.132,-.041),(.889,2.079,-.04),(.864,2.054,-.031),(.825,2.035,-.031),(.796,2.004,-.009),(.796,2.004,.05)],frame,.0023)
 box((0,-.026,2.094),(.964,.068,.093),frame,.005)
 box((0,.022,1.043),(.795,.044,2.001),frame,.0024)
 flat(0,1.043,.79,1.994,-.0011,back,UV)
 lathe(.315,1.037,[(0,.027),(-.009,.027),(-.017,.018),(-.049,.016),(-.05,.031),(-.059,.034),(-.07,.028)],black)
 disc(.316,-.001,.936,.013,.006,rim)
 for z in [.196,1.879]:rod((-.398,-.012,z-.059),(-.398,-.012,z+.059),.011,frame,18)
 # Twin black fittings on their surface-mounted backboard next to the door.
 wood=mat('Varnish | mounting plate','855637',.53)
 box((-.733,-.014,1.748),(.257,.027,.154),wood,.0033)
 for i in [-1,1]:
  x=-.733+i*.063
  lathe(x,1.748,[(-.028,.051),(-.038,.052),(-.042,.05),(-.051,.045),(-.056,.043),(-.073,.045),(-.085,.039),(-.098,.023),(-.099,.011)],black,24)
  disc(x,-.098,1.748,.009,.0054,alloy)
  screw(-.733+i*.11,-.028,1.81,.0038)
  tube([(x,-.027,1.803),(x,-.009,1.853),(x,-.007,H-.13)],.0046,lime,10)
part('WallHatch',(-W,2.257,.36))
with local(-W,2.257,0,pi/2):
 box((0,-.016,.375),(1.059,.035,.525),darkgreen,.005)
 box((0,-.036,.375),(1.048,.024,.512),green,.007)
 for height in [.214,.364,.514]:
  box((0,-.048,height),(.97,.008,.027),green,.004)
 for s in [-1,1]:
  for z in [.191,.383,.548]:
   rod((s*.526,-.039,z-.034),(s*.526,-.039,z+.036),.0116,green)
   rod((s*.526,-.039,z-.005),(s*.526,-.039,z+.004),.0123,darkgreen)
 for j in range(90):dab(R(-.51,.51),-.0488,R(.617,.629),R(.001,.036),R(.001,.008),random.choice([greeny,flaking]),n=7)
group('21 · Lift bank')
display=mat('Midnight acrylic','0a113a',.25,.12,emit='07176d',glow=.36)
digit=mat('Ice blue LED','57d7ff',.31,.1,emit='158aff',glow=6.8)
dormant=mat('Dark LED','10234a',.46,.12)
def digital(x,z,val):
 # seven segment glyphs, horizontal then vertical
 for i in range(7):
  active=i in {'1':[4,6],'2':[0,1,2,4,5],'3':[0,1,2,4,6],'9':[0,1,2,3,4,6],'8':[0,1,2,3,4,5,6]}[val]
  if i<3:t=0;xx=x;zz=z+(1-i)*.024
  else:t=pi/2;xx=x+.013*(-1 if i%2 else 1);zz=z+(.012 if i<5 else -.012)
  with local(xx,-.05985,zz,rot=Matrix.Rotation(t,4,'Y')):
   mesh([(u,0,v)for u,v in [(-.011,0),(-.009,-.002),(.009,-.002),(.011,0),(.009,.002),(-.009,.002)]],[tuple(range(6))],digit if active else dormant)
def portal(label,x,width,number,arrow):
 with local(-W,x,0,pi/2):
  part(label,(0,0,0))
  # A dark shaft backing, paired full sliding leaves and the guides inside the reveal.
  if label=='LiftB':
   # The second lift is permanently closed. Enclose the entire recess, including
   # the grazing sightlines past the stops, rather than relying on a back plate.
   block(-.552,.552,.197,.235,-.044,2.253,gap)
   for s in [-1,1]:
    box((s*(width/2+.065),.142,1.106),(.121,.155,2.278),roll)
   block(-.539,.539,.081,.217,2.003,2.244,roll)
   block(-.541,.541,.067,.214,-.037,.019,roll)
   # Dark rubber seam behind the two leaves, stopping just beyond the sill.
   box((0,.158,1.011),(.032,.014,1.991),seal,.001)
  else:
   # Pockets stay clear of both sets of travelling leaves. The lip sits flush with the cab sill.
   for s in [-1,1]:
    box((s*.901,.172,1.109),(.028,.22,2.26),gap)
    box((s*.724,.215,1.109),(.384,.022,2.256),black)
    box((s*.671,.164,.004),(.417,.15,.02),black)
   box((0,.13,2.142),(1.78,.096,.151),black)
   box((0,.181,.009),(.881,.074,.0165),roll,.0012)
   for y in [.146,.151,.16,.17,.177,.198,.208]:box((0,y,.01708),(.879,.0023,.0009),alloy,.00042)
   box((0,.215,.011),(.876,.007,.008),gap,.0005)
   box((0,.181,2.0645),(.867,.041,.009),milk,.001)
   for s in [-1,1]:box((s*.4415,.193,1.035),(.019,.017,2.034),milk,.001)
  for s in [-1,1]:
   part(label)
   box((s*(width/2+.061),.029,1.009),(.134,.121,2.058),milk,.0029)
   box((s*(width/2+.118),-.03,1.007),(.018,.014,2.024),milk,.0018)
   box((s*(width/2+.003),.011,1.008),(.009,.114,2.016),milk,.0013)
   box((s*(width/2+.021),.093,1.008),(.043,.009,2.02),roll,.0018)
   part(label+('Left' if s<0 else 'Right'),(s*.25*width,.126,1.006))
   box((s*(width*.25+.002),.126,1.011),(width*.5,.047,1.982),milk,.0029)
   box((s*.0072,.102,1.013),(.008,.0029,1.986),milk,.001)
   for i in range(12):
    xx=s*R(.017,width*.483);z=R(.037,.271)
    dab(xx,.1018,z,R(.001,.016),R(.001,.0035),chalking,n=6)
  part(label)
  box((0,.051,.009),(width+.010,.183,.017),alloy,.002)
  for y in [-.018,-.003,.014,.028,.042,.063,.078,.099,.12,.137]:
   box((0,y,.0175),(width,.003,.0019),roll,.00049)
  box((0,.031,2.125),(width+.269,.136,.232),milk,.0034)
  box((0,.036,2.012),(width,.12,.017),roll,.0021)
  box((0,.074,1.994),(width-.002,.041,.021),alloy,.0013)
  # Header cap and two etched screws either side of the LED strip.
  box((0,-.039,2.127),(width+.273,.012,.219),milk,.0023)
  box((0,-.047,2.123),(.244,.006,.114),milk,.002)
  box((0,-.053,2.123),(.217,.007,.101),alloy,.0023)
  box((0,-.056,2.123),(.202,.006,.089),display,.0018)
  for s in [-1,1]:
   for dz in [-.038,.038]:screw(s*.136,-.045,2.123+dz,.0034)
  for i,val in enumerate(number):digital((i-(len(number)-1)/2)*.043-(.011 if arrow else .013),2.123,val)
  if arrow:
   for s in [-1,1]:
    tube([(.057+.018*s,-.061,2.131),(.057,-.061,2.104)],.003,digit,6)
    tube([(.057+.018*s,-.061,2.143),(.057,-.061,2.116)],.0026,digit,6)
  part(label+'Call',(width*.5+.066,-.034,1.139))
  X=width*.5+.066
  box((X,-.034,1.139),(.088,.009,.192),milk,.0022)
  lathe(X,1.143,[(-.039,.021),(-.041,.021),(-.044,.018),(-.045,.016)],alloy)
  disc(X,-.045,1.143,.0155,.0016,black)
  disc(X,-.0465,1.143,.0131,.0026,alloy)
  for z in [1.124,1.167]:
   for dx in [-.0055,0,.0055]:disc(X+dx,-.039,z,.0014,.0009,roll,8)
  for z in [1.06,1.218]:screw(X,-.039,z,.0027)
  for s in [-1,1]:rod((X+s*.006,-.0494,1.14),(X,-.0494,1.146),.00086,seal,5)
portal('LiftA',lc1,.862,'1',False)
portal('LiftB',lc2,.824,'13',True)

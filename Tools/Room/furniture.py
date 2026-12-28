def drawer(x,y,z,w,h,m,k=-1):
 box('Drawer',(x,y,z),(19,w,h),m,4)
 for t in [-51,51]:tube('Pillar',[(x,y+t,z),(x+k*31,y+t,z)],5,steel)
 tube('Pull',[(x+32*k,y+t,z) for t in [-64,64]],6,steel)
covers=[navy,green,ivory,red,black,white,pine]
def books(x,y,z,k):
 for j in range(7):
  h=random.uniform(175,256);w=random.uniform(18,34)
  box('Binding',(x,y,z+h/2),(150,w,h),random.choice(covers),3)
  for t in (25,32,h-31):box('Title',(x+k*75,y,z+t),(1,w-5,3),gold)
  y+=w+2
group('Wardrobe')
for x,l in [(-1490,23),(-1275,470)]:box('Back' if l==23 else 'Foot',(x,1053,963 if l==23 else 38),(l,1218,1926 if l==23 else 76),maple,3)
for y in [454,994,1650]:box('Upright',(-1272,y,1001),(474,22,1870),maple,2)
for z in [79,675,971,1937]:
 y,w=(1051,1217)if z in (79,1937)else (725,538)
 box('Shelf',(-1270,y,z),(472,w,21),maple,2)
for i in range(3):drawer(-1031,723,185+194*i,506,191,maple,1)
for y,z,w,h in [(722,1451,510,939),(1322,1004,631,1835)]:
 box('Shaker front',(-1025,y,z),(21,w,h),maple,3)
 yy=y+(.5*w-54)*(1 if y<1000 else -1)
 tube('Pull',[(-1015,yy,1040),(-984,yy,1050),(-984,yy,1180),(-1015,yy,1190)],6,steel)
books(-1127,752,686,1)
for i in range(4):box('Manual',(-1140,588,701+31*i),(189,192,30),covers[i],2,(0,0,.052*i))
box('Archive',(-1275,983,2015),(284,422,132),brown,4)
box('Lid',(-1275,983,2079),(295,435,28),ivory,3)
group('Bed')
for y in [-1270,1270]:
 for yy in (y-274,y+274):box('Upright',(1272,yy,811),(465,23,1622),cherry,3)
 for z in [40,692,968,1262,1606]:box('Shelf',(1270,y,z),(464,540,21),cherry,2)
 if y<0:
  box('Door',(1030,y,822),(21,532,1552),cherry,3)
  tube('Handle',[(1027,y+210,882),(988,y+210,891),(988,y+210,1080),(1027,y+210,1088)],7,steel)
 else:
  for i in range(3):drawer(1031,y,155+211*i,516,205,cherry)
  books(1130,y+11,703,-1);books(1188,y-216,1273,-1)
  for j in range(3):box('Books',(1186,y+58,992+j*33),(231,264,32),covers[3-j],3,(0,0,.063*j))
  ball('Football',(1198,y-132,804),(101,101,101),ivory)
  for a in circ(5):ball('Patch',(1114,y-132+44*cos(a),804+44*sin(a)),(13,25,25),black,.76,10)
box('Sideboard',(1462,0,594),(39,1976,1044),pine,4)
box('Trim',(1455,0,1131),(78,1976,57),cherry,7)
for i in range(23):sticker((1441,random.uniform(-846,846),random.uniform(628,1024)),(0,0,1),(0,1,0),random.uniform(9,28))
for y in [-969,969]:box('End',(1021,y,325),(898,34,647),cherry,14)
box('Base',(1021,0,198),(865,1914,318),cherry,9)
box('Mattress',(1021,0,393),(833,1898,169),linen,49)
for y in [-927,927]:tube('Post',[(592,y,126),(592,y,528)],13,steel)
tube('Guard rail',[(592,-951,522),(592,951,522)],18,brown,16)
def duvet(u,v):
 x=605+819*u;y=-945+1888*v
 rip=6*sin(15*u+12*v)+4*cos(41*v-18*u)+4*sin(27*u+sin(25*v)*3)+2*sin(100*u+v*21)
 h=521+rip*(.8+.6*cos(18*v))+14*sin(u*9-v*2)+18*sin(v*16+u*5)
 return (x+4*sin(31*v),y+9*cos(u*18),h-145*exp(-u*53)-82*exp((u-1)*53)-68*(exp((v-1)*63)+exp(-v*63)))
solid(grid('Patchwork',[[duvet(u,v)for u in seq(0,1,60)]for v in seq(0,1,110)],mat('Cotton',tex='bed.jpg',grain=881),False,False,texture=True),22)
pillow=mat('Sage cotton','b7b68b',.84,grain=990)
ball('Pillow',(1021,-745,618),(337,202,99),pillow,.61,36,(-.27,.05,-.08))
ring('Piping',(1021,-745,619),(337,-32,-12),(19,203,-51),3,pillow)
group('Side chair')
for x in [-1391,-1028]:
 for y in [-227,191]:tube('Leg',[(x,y,1),(x,y,889 if x<-1200 else 449)],12,iron)
ball('Seat',(-1207,-19,450),(219,235,38),eb,.29)
ball('Back',(-1408,-19,776),(34,242,173),eb,.34)
group('Uniform')
# Jacket hung on backrest in a natural drape
def jacket(u,t):
 x=-1333+97*t+12*sin(13*u+5*t)+7*sin(29*u+t)
 return (x,-19+(449-52*t)*u,938-75*u*u-550*t+13*sin(12*u+2*t))
solid(grid('Blazer',[[jacket(u,t)for u in seq(-.5,.5,39)]for t in seq(1,0,31)],navy,False,False),8)
for k in [-1,1]:
 cable('Sleeve',[(-1376,-19+174*k,908),(-1300,-19+225*k,819),(-1211,-19+251*k,639),(-1199,-19+245*k,357)],54,navy,18)
 ball('Cuff',(-1198,-19+245*k,361),(48,42,18),white,.5)
 face('Lapel',[(-1294,-19,658),(-1292,-19+151*k,878),(-1292,-19+107*k,892),(-1300,-19+120*k,925)],eb)
mesh('Pressed shirt',[(-1304,-119,936),(-1304,-19,689),(-1304,81,936)],[(0,1,2)],linen)
mesh('Tie',[(-1299,-44,928),(-1299,-19,900),(-1299,-38,744),(-1299,-19,716),(-1299,0,744),(-1299,-19,900),(-1299,6,928)],[(0,1,6),(2,3,4,5)],red)
for z in [625,533]:ball('Button',(-1286+(650-z)*.2,-19,z),(7,10,10),gold)
group('Backpack')
bag=mat('Black nylon','1c2023',.65,grain=1095)
bag2=mat('Charcoal ripstop','333739',.72,grain=1025)
ball('Body',(-1160,-534,218),(108,146,224),bag,.55,36,(0,-.11,0))
for i in [-1,1]:ring('Strap',(-1265,-534+80*i,205),(54,0,0),(0,26*i,189),14,black)
ring('Handle',(-1189,-534,433),(0,45,0),(0,0,43),8,ink)
ball('Gusset',(-1072,-534,276),(50,130,113),bag2,.55,32,(0,-.23,0))
ball('Pocket',(-1047,-534,104),(53,131,99),bag,.37,32)
for z,x,w,h in [(276,-1043,126,108),(109,-1016,128,95),(220,-1143,147,225)]:
 tube('Piping',[(x-24*sin(t),-534+w*sp(cos(t),.67),z+h*sp(sin(t),.67)) for t in circ(50)],5,ink,8,True)
box('Zip',(-991,-534,154),(8,231,10),black,3)
box('Tab',(-984,-603,137),(8,11,38),steel,2,(.2,0,0))
box('Label',(-992,-458,64),(3,37,19),white,1)

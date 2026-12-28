group('Workstation')
# 115 cm desk, 75.5 cm worktop
box('Desktop',(421,1572,738),(1150,600,34),honey,9)
for x in [-134,190,972]:box('Upright',(x,1572,361),(25,557,722),honey,3)
box('Rear apron',(427,1826,485),(1074,17,444),honey,2)
box('Plinth',(27,1568,55),(333,514,98),honey,3)
for i in range(4):
 z=173+151*i
 box('Drawer',(27,1293,z),(297,23,148),honey,4)
 for t in [-24,78]:tube('Pillar',[(t,1288,z+25),(t,1257,z+25)],5,steel)
 tube('Pull',[(-35,1257,z+25),(89,1257,z+25)],6,steel)
 box('Label',(27,1279,z-22),(92,5,21),brown,3)
box('Keyboard shelf',(582,1556,650),(748,470,21),honey,5)
group('Tower')
# Side window facing the chair, amber reflection and cyan cooler
shell=mat('Gunmetal','232328',.33,.48)
darkglass=mat('Tempered glass','333747',.141,.51,alpha=.21)
mb=mat('PCB','172027',.47,.38)
blue=mat('Status LED','557ed5',.44,glow=2.7)
case_x=839
for x in [764,919]:
 for y in [1397,1760]:box('Foot',(x,y,766),(40,47,22),ink,7)
for z in [789,1221]:box('Panel',(839,1574,z),(206,446,26),shell,9)
box('Front',(839,1378,1009),(200,58,431),black,9)
box('Bezel',(839,1350,1007),(197,11,422),shell,5)
box('Mark',(839,1343,845),(26,3,4),steel,1)
box('Intake',(741,1375,1010),(11,32,313),ink,4)
for i in range(30):box('Fin',(734,1375,858+i*10.4),(7,32,2.2),shell,.9)
for y in [1413,1785]:box('Frame',(837,y,1006),(200,20,415),black,5)
box('Spine',(936,1575,1006),(11,424,424),black,5)
box('Motherboard',(923,1602,1052),(7,334,290),mb,2)
box('12V',(842,1602,839),(181,366,80),shell,5)
box('Badge',(749,1494,840),(3,47,13),eb,1)
box('GPU',(837,1640,967),(155,281,41),black,7)
for i in range(25):box('Fin',(758,1559+i*8,969),(3,3,27),iron,1)
for y in [1461,1471,1481,1491]:box('Memory',(898,y,1102),(45,6,137),eb,2)
box('Heatsink',(860,1603,1101),(103,126,126),iron,8)
for i in range(18):box('Fin',(859,1603,1044+i*6.6),(93,135,2),steel)
tube('Fan housing',[(782,1603,1103),(811,1603,1103)],66,black,36)
glacial=mat('Cooler fins','118098',.31,.24,glow=1.09)
for a in circ(11):
 ball('Blade',(778,1603+35*cos(a),1103+35*sin(a)),(6,23,10),glacial,.87,10,(a+.51,0,0))
for r,m in [(60,cyan),(54,cyan),(44,glacial),(19,cyan)]:ring('LED',(773,1603,1103),(0,r,0),(0,0,r),3.7,m,46)
tube('Hub',[(765,1603,1103),(787,1603,1103)],17,black,20)
face('Glass',[(735,y,z)for y,z in [(1790,789),(1412,789),(1412,1220),(1790,1220)]],darkglass)
for y in [1427,1777]:
 for z in [809,1201]:tube('Thumb screw',[(732,y,z),(740,y,z)],6,steel,12)
for i in range(3):box('USB',(798+i*27,1405,1234),(16,7,2),ink,1)
tube('Power',[(904,1405,1234),(904,1405,1237)],8,blue,18)
cable('Loom',[(911,1502,1127),(885,1467,1183),(776,1440,1124),(767,1470,972),(830,1441,867)],6,eb)
group('Peripherals')
for k in [-1,1]:tube('V leg',[(351,1732,767),(351+191*k,1606,764)],9,black)
tube('Panel support',[(351,1733,764),(351,1733,1021)],26,shell,16)
box('IPS monitor',(351,1691,1015),(583,32,344),black,7)
box('Rear shell',(351,1713,1014),(526,29,301),eb,14)
box('Lower trim',(351,1675,853),(575,9,15),shell,3)
face('Display',[(x,1674,z)for x,z in [(68,865),(634,865),(634,1182),(68,1182)]],mat('Monitor',tex='screen.png',r=.26,glow=1.92))
ball('Power',(616,1668,854),(2,2,2),blue)
for x in [105,215,567]:cable('Cable',[(351,1725,976),(372,1768,810),(x,1790,760),(x-25,1885,744),(x,1890,537)],3,black)
box('Desk mat',(354,1468,757),(717,332,4),ink,2)
rgb=[mat('Light '+str(i),c,glow=2.52)for i,c in enumerate(['69deda','87ca74','ffc459','eb6c6d','ef71d3','747bed'])]
def border():
 for x,y,a in [(696,1618,0),(12,1618,pi/2),(12,1318,pi),(696,1318,1.5*pi)]:
  for t in seq(a,a+pi/2,6):yield (x+16*cos(t),y+16*sin(t),758)
tube('Stitched RGB',list(border()),1.75,rgb[-2],6,True)
box('Keyboard',(310,1440,772),(437,154,22),black,8)
for j in range(6):
 y=1377+j*25
 for i in range(20):
  if i in (15,):continue
  if not j and i in range(5,11):continue
  x=108+i*21+((3*j)%7 if i<14 else 3)
  if not j and i==4:x+=63
  w=145 if (i==4 and not j) else 19
  box('Switch',(x,y,783),(w+1,23,5),rgb[int(i/3.5)],1)
  box('Cap',(x,y,790),(w,21,10),eb,2)
  box('Legend',(x-3,y+3,795),(4,2,1),rgb[int(i/3.5)])
ball('Mouse',(625,1444,781),(35,61,23),black,.73,22)
ring('Scroll',(624,1478,800),(0,12,0),(0,0,10),3,cyan,16)
for k in [-1,1]:
 cable('Light pipe',[(625+k*26,1410,784),(625+k*34,1445,784),(625+k*26,1490,784)],1.9,cyan)
cable('USB',[(625,1495,776),(606,1553,761),(660,1669,761),(691,1809,760),(775,1827,788),(789,1802,942)],2,black)
cable('USB',[(302,1514,775),(232,1559,764),(168,1636,761),(220,1719,761),(323,1771,765)],2,black)
# Office chair
group('Office chair')
chair=mat('Basket weave','35343a',.78,grain=778)
X,Y=228,922
def rotate(t,x,y,z):return X+x*cos(t)-y*sin(t),Y+x*sin(t)+y*cos(t),z
for a in circ(5):
 cable('Spoke',[rotate(a,r,0,z)for r,z in [(0,132),(130,123),(240,101),(291,87)]],21,iron)
 tube('Axle',[rotate(a,290,0,49),rotate(a,290,0,90)],12,steel)
 for t in [-14,14]:
  tube('Castor',[rotate(a,290,t+j,34)for j in [-10,10]],34,black,20)
  tube('Hub',[rotate(a,290,t+j,34)for j in [-11,11]],14,eb,16)
tube('Lift',[(X,Y,z)for z in [67,131,139,337,341,420]],[42,42,37,37,23,23],iron,20)
ball('Shell',(X,Y,430),(253,232,46),black,.45)
ball('Seat',(X,Y,478),(260,241,59),chair,.54,32)
for k in [-1,1]:
 cable('Armrest frame',[(X+k*151,Y-94,432),(X+k*258,Y-94,432),(X+k*286,Y-88,523),(X+k*286,Y-67,681)],19,black)
 ball('Rest',(X+k*285,Y-15,686),(38,164,18),black,.47)
cable('Support',[(X,Y,423),(X,Y-226,426),(X,Y-257,489),(X,Y-252,648)],28,black)
ball('Back shell',(X,Y-247,764),(249,52,239),black,.56,36,(.108,0,-.045))
ball('Back cushion',(X,Y-219,776),(254,53,243),chair,.56,36,(.108,0,-.045))
tube('Piping',[(X+250*sp(cos(t),.56),Y-236-27*sin(t)-10*cos(t),774+239*sp(sin(t),.56))for t in circ(64)],3,eb,7,True)
tube('Tilt knob',[(X,Y-264,534),(X,Y-312,534)],38,black,18)

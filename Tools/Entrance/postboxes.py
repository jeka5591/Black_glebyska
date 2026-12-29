"""Hand-numbered mailboxes, paired locks and the wall-mounted light and wiring."""
group('22 · Mail')
mail=mat('Baked enamel | stencils','918f83',.55,.18,'Mail')
steelbox=mat('Box carcass','908e83',.59,.18)
steelbox2=mat('Dull folded lip','736f67',.56,.27)
steelbox3=mat('Pressed margin','aaa598',.55,.2)
lock=mat('Chromed lock','bfbdb9',.23,.9)
royal=mat('Blue letter box','22598e',.4,.13)
underpaint=mat('Blue paint worn off','b0af9a',.6)
def boxes(name,xo,z,ids):
 part(name,(xo,0,z))
 w=.1695;h=.354
 for g in range(len(ids)//4):
  x=xo+(g*4+2-.5*len(ids))*w
  level=z+R(-.0027,.0027)
  with local(x,0,level,rot=Matrix.Rotation(R(-.007,.007),4,'Y')):
   box((0,-.013,0),(w*4-.006,.03,h+.016),steelbox2,.0027)
   box((0,-.096,0),(w*4-.01,.152,h-.012),steelbox,.003,1)
   box((0,-.174,0),(w*4-.006,.015,h+.004),steelbox2,.0026,1)
   box((0,-.097,-h*.5),(.671,.179,.013),steelbox,.0023)
   box((0,-.181,.175),(.672,.019,.013),steelbox,.0021)
   for i in [0,1,2,3]:
    X=(i-1.5)*w
    num=ids[g*4+i]
    mm=steelbox if i%2 else steelbox3
    # Deep letter slot in the top, with a folded steel edge.
    box((X,-.098,.177),(w-.004,.171,.009),steelbox,.0016,1)
    box((X,-.095,.182),(.022,.151,.002),steelbox2,.00057,1)
    box((X,-.096,.1834),(.017,.147,.0024),gap,.00067,1)
    for s in [-1,1]:
     box((X+s*.0102,-.096,.184),(.002,.15,.0031),mm,.0007,1)
    block(X+w*.5-.0049,X+w*.5-.002,-.179,-.004,.175,.1849,steelbox2,.00059,1)
    with local(X,-.179,0,R(-.014,.012)):
     x1=-w*.5+.003;x2=w*.5-.003
     box((0,-.005,0),(w-.006,.011,h-.006),mm,.002,1)
     # Stamped steel door with a recessed centre and unique painted number.
     vt=[];fs=[]
     for j,(sw,sh,Y)in enumerate([(w-.008,h-.007,-.0103),(w-.010,h-.009,-.0121),(w-.017,h-.016,-.0121),(w-.02,h-.019,-.0109)]):
      vt+=rect(0,0,sw,sh,Y)
      if j:fs+=bridge((j-1)*4)
     fs.append((12,13,14,15))
     U=(num-1)%12;V=(num-1)//12
     mesh(vt,fs,mail,[((U+.5+vx/w)/12.,1.-(V+.5-vz/h)/7.) for vx,vy,vz in vt])
     # Screw holes, two air holes low down and a small cylinder with a vertical keyway.
     for xx in [-.025,.024]:
      disc(xx,-.01092,-.127,.0036,.00039,steelbox2,9)
      disc(xx,-.01121,-.127,.0027,.00046,gap,9)
     u,v=-.053,R(-.017,.012)
     disc(u,-.011,v,.0126,.0017,steelbox2,12)
     if num not in (9,17,25,48):
      lathe(u,v,[(-.012,.0113),(-.016,.0115),(-.018,.0101),(-.019,.0089)],lock,16)
      disc(u,-.0191,v,.0078,.0006,alloy,12)
      with local(u,-.02,v,rot=Matrix.Rotation(R(-.35,.35),4,'Y')):
       box((0,0,0),(.0024,.0008,.0095),gap)
     else:disc(u,-.0128,v,.0085,.0003,gap,12)
     if num in [14,9,23,39,41,49,6]:
      for j in range(10):
       dab(R(-.076,-.049),-.0123,R(-.17,-.135),R(.001,.008),R(.002,.009),random.choice([tarnish,rust]),n=6)
     if num in [12,16,19,21,24,28,30,44,47,51]:
      for j in range(10):
       dab(R(-.062,.062),-.01121,R(.073,.124),R(.001,.024),R(.002,.009),steelbox,n=6)
with local(0,END):
 boxes('EndMail',-.034,1.241,[14,15,17,16,9,10,11,12])
with local(-W,0,0,pi/2):
 boxes('EntryMail',2.315,1.281,list(range(49,57)))
with local(W,0,0,-pi/2):
 boxes('UpperMail',-4.237,1.277,[1,2,3,4,5,6,7,8,13,18,19,20,21,22,23,24])
 boxes('LowerMail',-4.237,.811,list(range(25,41)))
 part('BlueBox',(-5.788,0,1.26))
 x=-5.788;z=1.252
 box((x,-.066,z),(.197,.134,.369),royal,.0053)
 box((x,-.135,z),(.176,.011,.351),royal,.0038)
 box((x,-.063,z+.189),(.201,.145,.013),steelbox,.003)
 box((x,-.141,z+.111),(.136,.008,.013),black,.001)
 box((x,-.146,z+.121),(.15,.021,.009),royal,.0025)
 lathe(x+.043,z-.09,[(-.139,.011),(-.145,.013),(-.151,.011)],alloy,14)
 for j in range(47):
  dab(R(x-.065,x+.064),-.1409,R(z-.05,z+.101),R(.004,.016),R(.004,.013),underpaint,n=7)
 for i in range(5):disc(x-.041+.02*i,-.1411,z-.061,.0026,.00074,seal,8)
group('23 · Noticeboard')
notice=mat('Layers of glue | old noticeboard','402722',.68,.016,'Board')
diffuser=mat('Milk glass | fluorescent','fffcee',.28,.01,emit='fff4e3',glow=4.05)
for r in [-1,1]:
 with local(W*r,0,0,-pi/2*r):
  part('CableTray')
  block(min(-5.996*r,-.41*r),max(-5.996*r,-.41*r),-.024,0,2.426,2.461,lime,.0016)
  block(min(-5.996*r,-.41*r),max(-5.996*r,-.41*r),-.029,-.021,2.424,2.463,milk,.001)
  for y in [2.78,4.52,5.75]:
   box((-r*y,-.015,2.444),(.023,.037,.044),lime,.002)
with local(0,END):block(-1.002,1.002,-.023,0,2.422,2.469,lime,.002)
with local(W,0,0,-pi/2):
 part('Board',(-4.81,0,1.866))
 with local(-4.81,0,1.866,rot=Matrix.Rotation(.006,4,'Y')):
  box((0,-.021,0),(1.117,.04,.606),frame,.0043)
  flat(0,0,1.112,.603,-.0412,notice,UV)
  for s in [-1,1]:
   for k in [-1,1]:screw(.532*s,-.0415,.272*k,.004,black)
  for j in range(32):
   x=R(-.491,.511);z=R(-.272,.275)
   scrap(x,-.0417,z,R(.007,.06),R(.007,.047),R(-.48,.41),random.choice([steelbox,pale,chalking,printed]),1.26,R(.0005,.0018))
 part('Lamp',(-4.07,0,2.332))
 with local(-4.07,0,2.332):
  box((0,-.042,0),(.568,.076,.109),white,.017,3)
  box((0,-.083,0),(.543,.024,.094),steelbox2,.009)
  box((0,-.099,0),(.532,.053,.087),diffuser,.0211,5)
  for s in [-1,1]:
   box((s*.265,-.083,0),(.021,.071,.104),milk,.0081)
   for t in [-.03,.03]:screw(s*.263,-.118,t,.0027)
  box((0,-.015,.082),(.024,.025,.066),lime,.0014)
 for z in [2.443]:
  lathe(-5.885,z,[(0,.045),(-.022,.045),(-.029,.041),(-.035,.037)],roll)
  rod((-5.885,-.038,z),(-5.885,-.042,z),.004,black,8)

"""Printed surfaces, distressed notice boards and old ceramic flooring."""
from pathlib import Path
import surface as surf
from surface import *
def setup(*args):
 surf.setup(*args)
 globals().update({key:getattr(surf,key)for key in ('x','y','w','h','fx','fy','rng')})
def papers(name):
 outside=name=='Posters'
 W,H=(832,2048) if outside else (1344,728)
 setup(W,H,218 if outside else 273)
 if outside:
  base=np.float32(Image.open('maps/Utility.jpg'))
  surface=np.float32(Image.open('maps/UtilityM.jpg'))[:,:,1]
 else:
  base=np.array([50,35,32])+rgb(5*noise(1)+noise(5)*4+noise(38)*6+noise(8,130)*4)
  surface=145+noise(28)*8
 a=noise(1);b=noise(2.6);n=noise(6);q=noise(17);k=noise(41)
 elev=.27*b+.13*a+.21*n
 lrg=np.zeros_like(x)
 # Accumulate layers of mostly removed notices. Adhesive stays at corners and along edges.
 for j in range(5):
  mask=Image.new('L',(W,H));ink=Image.new('L',(W,H))
  d=ImageDraw.Draw(mask);e=ImageDraw.Draw(ink)
  for _ in range(41 if outside else 38):
   u=rng.integers(165,490) if outside else rng.integers(-100,W-50)
   v=rng.integers(308,620) if outside else rng.integers(-120,H-30)
   l,t=int(rng.integers(91,285)),int(rng.integers(121,319))
   u2=u+l;v2=v+t
   if outside:u2=min(u2,rng.integers(640,704));v2=min(v2,rng.integers(750,849))
   if rng.random()>.43:
    d.rectangle((u,v,u2,v2),fill=rng.integers(73,194).item(),outline=255,width=int(rng.integers(5,18)))
   else:
    d.polygon([(u,v),(u2,v),(u2-9,v+22),(u+l*.63,v+17),(u+14,v2),(u,v2)],fill=231)
   for i in range(9):
    u0=int(u+(.64 if i%2 else .16)*l)
    e.line((u0,v+9+i*9,u0+int(l*.16),v+9+i*9),fill=int(rng.integers(40,120)),width=5 if i==0 else 2)
  mask=np.float32(mask)/255
  vx=10*noise(25)+4*noise(6)+1.76*noise(1)
  vy=7*noise(34)+5*noise(5)+1.3*a
  dist=map_coordinates(mask,[fy+vy,fx+vx],order=1,mode='nearest')
  hole=noise(55)*.76+noise(26)*.51+noise(5)*.51+noise(2)*.24+noise(1)*.19
  hole+=noise(8,84)*.34
  alpha=unit((hole+(mask*.56+dist*.44)*1.51-(1.08 if outside else 2.08)-.11*j)*6)*unit(dist*3+mask*.9)
  alpha*=unit((dist+mask-.22)*1.5)
  shade=blur(alpha,2.1)
  height=blur(alpha,.58)
  fib=noise(2,34)*7.1+noise(5,76)*5.5+noise(66)*9+k*7+b*6+a*8
  col=np.array([144,111,77])+np.array([20,24,29])*j if outside else np.array([118,113,102])+np.array([22,23,26])*j
  base*=rgb(1.-.52*np.roll(shade,(5,2),axis=(0,1)))
  base=tint(base,alpha,rgb(fib-np.float32(ink)*.58+30*(1.-shade))+col)
  elev+=height*2.6+shade*1.72+alpha*(.53*n+.41*b+.28*a)
  lrg=unit(lrg+alpha)
 sc=scratches(230,24,1.3)
 if outside:sc*=lrg
 base+=rgb(sc*28)
 write(name,base,elev-.92*sc,.245,surface*(1.-lrg)+lrg*(186+6*q),41*(1.-lrg) if outside else 9)
def paperlabel():
 # Indistinct small maintenance tags on the exterior. No actual phone numbers.
 setup(576,284,541)
 a=noise(1);s=noise(9);q=noise(35)
 e=Image.new('L',(w,h));d=ImageDraw.Draw(e)
 d.rounded_rectangle((14,13,w-15,h-16),radius=15,outline=212,width=6)
 for z,txt,size in [(56,'ДОМОФОН',51),(132,'СЕРВИС',75),(217,'ТЕХОБСЛУЖИВАНИЕ',33)]:
  d.text((w/2,z),txt,fill=254,font=font(size),anchor='mm')
 p=unit(np.float32(e)/255-.31*unit(a+s+.6*q-1.05))
 c=[244,204,37]+rgb(q*4+s*5+a*9)
 save('Tag',tint(c,p*.78,rgb(a*9)+[55,35,24]),94)
 e=Image.new('L',(w,h));d=ImageDraw.Draw(e)
 d.line((6,11,w-9,11),fill=181,width=6);d.line((18,h-20,w-26,h-20),fill=234,width=5)
 for j in range(7):
  for i in range(6):
   d.line((22+i*87,149+16*j,22+i*87+rng.integers(29,78),149+16*j),fill=int(rng.integers(102,191)),width=7)
 d.text((w*.5,81),'ОБЪЯВЛЕНИЕ',font=font(64),anchor='mm',fill=249)
 save('Print',rgb(q*5+s*4+a*9)+[227,227,220]-rgb(np.float32(e)*unit(.53+.22*q+.11*a)))
def boxes():
 setup(1536,1664,371)
 a=noise(1);n=noise(2.5);s=noise(8);q=noise(21);k=noise(60)
 xx=(x*12)%1;yy=(y*7)%1
 edge=np.minimum(np.minimum(xx,1-xx)*w/12,np.minimum(yy,1-yy)*h/7)
 smudge=g((xx-.148)/.121)*g((yy-.49)/.116)
 ox=g(edge/5)
 v=a*.37+n*.48+s*.35+q*.5+k*.46+.62*smudge+.4*g(yy/.19)+1.16*ox
 sc=scratches(790,13)
 chip=unit((v-2.57)*2+.46*sc)
 rust=unit((v-1.84)*2)*unit(ox+.96*smudge+.5*g(yy/.138)+.21*chip)
 pal=rng.normal(size=(7,12,3))*[4,4,4]+rng.normal(size=(7,12,1))*8
 numbers=Image.new('L',(w,h));d=ImageDraw.Draw(numbers)
 for i in range(1,85):
  u=(i-1)%12;t=(i-1)//12
  size=int(rng.integers(26,35)) if i<=17 else int(rng.integers(21,29))
  filled=int(rng.integers(108,210)) if i>17 else (76 if i==16 else int(rng.integers(209,255)))
  d.text((u*128+64+rng.integers(-10,9),t*h/7.+50+rng.integers(-6,7)),str(i),font=font(size),anchor='mm',fill=filled)
  if i%3!=0:
   d.line((u*128+60,t*h/7.+25,u*128+58,t*h/7.+76),fill=0,width=2)
 ink=unit(np.float32(numbers)/255-.37*unit(n+.66*a+.4*s-1.1))
 c=rgb(2.98*a+3.1*n+3.45*s+3.12*q+2.67*k+6.6*sc-18*ox)+[159,159,153]+pal[np.int32(fy/h*7),np.int32(fx/w*12)]-rgb(smudge)*[9,11,14]
 c=tint(c,rust,rgb(s*9+a*9+5*q)+[115,76,45])
 c=tint(c,ink,rgb(s*4+a*4)+[227,223,195])
 c=tint(c,chip,rgb(s*5+a*7)+[77,62,47])
 write('Mail',c,.37*n+.13*a+.61*ink+.23*s-.38*sc-chip,.174,135+6*k+6*q+11*rust-19*smudge+39*ink,49+83*chip-38*ink)
def tile():
 setup(1064,3192,924)
 a=noise(1);n=noise(3.2);s=noise(9);q=noise(25);k=noise(79);d=noise(251)
 # 19 x 57 tiles of 105 mm each, starting from the entrance sill
 xx=(x*19)%1;yy=(y*57)%1
 ix=(x*19).astype('i');iy=(y*57).astype('i')
 edge=np.minimum(np.minimum(xx,1-xx),np.minimum(yy,1-yy))*56
 v=.37*a+.42*n+.72*s+.59*q+.45*k+.29*d
 sc=scratches(1240,7,.81)
 spots=unit((.32*a+.64*n+.52*s+.28*q-2.15)*2)
 crack=unit((.61*n+.55*s+.27*q+.36*a+1.23*g(edge/2.)-2.67)*2)
 tone=rng.normal(size=(57,19,1))*9.1+rng.normal(size=(57,19,3))*[4.,4.,4.]
 pal=tone[iy,ix]
 gray=unit((.52*s+.16*a+.14*n+.5*q+.51*k+.39*d-1.07)*1.3)
 ox=g(edge/2.1)
 c=rgb(3.65*a+3.47*n+3.67*s+2.92*q+2.54*k+4*sc-8*ox-6.31*d)+[143,99,62]+pal
 c+=rgb(g((x-.51)/.27))*[-13,-7,4]
 c=tint(c,gray*.37,rgb(v*8)+[84,67,53])
 c=tint(c,unit(crack+.31*spots),rgb(v*6)+[84,62,45])
 c+=rgb(unit(2*spots-1.4)*unit(1.2*q))*[41,44,47]
 # Glaze has worn away along the routes from the entrance and at the two stops.
 lanes=g((x-.51)/.22)*g((y-.54)/.52)
 turn=g((x-.26)/.26)*(g((y-.599)/.10)+.67*g((y-.883)/.08))
 wear=unit(.53*lanes+.61*turn+.073*q+.091*k)
 # Irregular lines in the glaze. Their albedo, normals and roughness share a mask.
 cracks=Image.new('L',(w,h))
 pen=ImageDraw.Draw(cracks)
 def line(x0,y0,x1,y1,amount,steps,bend):
  points=[]
  for i in range(steps+1):
   t=i/steps;falloff=np.sin(np.pi*t)
   u=x0+(x1-x0)*t+falloff*rng.normal()*bend
   v=y0+(y1-y0)*t+falloff*rng.normal()*bend
   points.append((u*56,h-v*56))
  pen.line(points,fill=amount,width=1)
  if steps>7:
   x0,y0=points[steps//2]
   x0/=56;y0=(h-y0)/56
   line(x0,y0,x0+rng.uniform(-.45,.42),y0+rng.uniform(-.37,.37),int(amount*.67),4,.028)
 for i,j,dx,dy in [(6,33,1.52,1.12),(11.3,36,1.5,-1.15),(5.2,36,-.59,-1.05),(8.2,31,1.29,-1.81),(3.25,37,.74,-1.2),(8.25,48,.85,1.6),(14.6,32,1.4,.75),(12,26,-1.52,-.96),(4.1,50,-.64,1.97),(11.8,41,-.81,1.14),(10.32,15,-.82,-.97),(8.16,8,.64,-.83),(7.7,22,.86,-.9)]:
  line(i,j,i+dx,j+dy,int(rng.uniform(170,252)),12,.046)
 fissure=np.float32(cracks)/255.
 darkening=blur(fissure,1.68)*1.36
 pit=unit((.37*a+.67*n+.46*s+.38*q+.38*k+1.6*g(edge/3.6)+.32*wear-3.13)*2.12)
 eroded=unit((.44*a+.50*n+.61*s+.39*q+.5*k+.79*g(edge/3.7)+.62*wear-2.95)*1.27)
 brown=unit((.3*a+.26*n+.66*q+.72*s+.58*k+.41*d+1.21*wear-2.47)*.76)
 c+=rgb(wear+sc*.34)*[6,8,9]-rgb(darkening)*[23,20,20]
 c=tint(c,brown*.65,[82,55,35]+rgb(v*6))
 c=tint(c,eroded,[182,152,116]+rgb(v*9))
 c=tint(c,unit(pit+.92*fissure),rgb(7*v)+[57,42,30])
 c=tint(c,((ix==6)&(iy==34))*.71,rgb(5*v)+[79,56,39])
 rel=.21*a+.32*n+.35*s+q*.34-.87*crack-.51*sc-.34*spots-1.6*pit-.6*eroded-1.5*fissure
 rough=106+8*v+13*gray+15*ox+8*k+8*d+13*spots-13*wear+38*brown+57*pit+44*fissure+28*eroded
 write('Tile',c,rel,.217,rough)
def repair():
 # Smaller aggregate and an old, brushed edge distinguish the patch from the porch.
 setup(392,716,271)
 a=noise(1);b=noise(3.1);d=noise(17);s=noise(55);n=noise(123);drag=noise(5,42)
 sand=unit((.32*a+.55*b+.46*d-1.64)*2.8)
 pit=unit((-.44*a-.66*b-.43*d+.3*s-1.99)*2.)
 r=unit((x-.11)*10)*unit((.35-abs(y-.5))*15)
 edge=g(np.minimum(abs(x-.247),abs(y-.51)-.234)/.035)*unit(1.0+s*.47)
 sc=scratches(230,12,1.2)
 c=rgb(5*a+4*b+4*d+4*s+3.1*n+2.7*drag+6*r-7*edge+5*sc+35*sand-32*pit)+[125,106,88]
 write('Repair',c,.38*a+.72*b+.76*d+.41*drag+1.3*sand-2*pit-.75*sc,.197,153+8*d+10*s-8*r+14*pit)
if __name__=='__main__':
 args=sys.argv[1:] or ['papers','paperlabel','boxes','tile','repair']
 for s in args:
  if s=='papers':papers('Posters');papers('Board')
  else:globals()[s]()

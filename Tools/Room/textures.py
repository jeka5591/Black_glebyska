import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
rng=np.random.default_rng(591)
h,w=420,1584
y,x=np.mgrid[0:h,0:w].astype('f')
def grad(w0,h0):
 return np.asarray(Image.fromarray(np.float32(rng.normal(size=(h0,w0)))).resize((w,h),Image.Resampling.BICUBIC))
def g(z):return np.exp(-z*z)
def save(file,col):Image.fromarray(np.uint8(np.clip(col,0,255))).save(file,quality=94)
colors=[[178,117,60],[131,126,118],[109,56,36],[218,176,112],[211,142,58]]
for j,name in enumerate(['Pine','Oak','Cherry','Maple','Honey']):
 v=y+2.7*grad(4,4)+7*np.sin(x*.006+y*.021)+2.5*grad(8,10)
 knots=np.zeros_like(x)
 for _ in range([6,3,1,1,4][j]):
  X,Y=rng.uniform(40,w-40),rng.uniform(14,h-14)
  R=rng.uniform(6,23)
  d=((x-X)/1.8)**2+(y-Y)**2
  v-=(y-Y)*g(np.sqrt(d)/R*.63)*.92
  knots+=g(np.sqrt(d)/R)*(-41+14*np.sin(np.sqrt(d)*1.3))
 v+=grad(22,16)*.69
 fiber=(np.cos(v*.84+np.sin(v*.112+np.sin(x*.012))*3.4)*.5+.5)**4
 low=grad(5,13)*6+grad(17,37)*3+grad(9,124)*5+grad(29,388)*3
 val=(low-22*fiber+knots+5+1.52*grad(700,300)+2.1*rng.normal(size=x.shape))*[1.22,1,.6,.77,1.08][j]
 save(name+'.jpg',np.array(colors[j])+val[:,:,None]*[1,.9,.72])
 ny,nx=np.gradient(val)
 save(name+'_N.jpg',np.stack([128-nx*.88,128+ny*.91,x*0+252],2))
h,w=1580,800
im=Image.new('RGB',(w,h),(216,214,199));d=ImageDraw.Draw(im)
for k in range(153):
 a,b=rng.uniform(-50,w+50),rng.uniform(-50,h+50);W,H=rng.uniform(23,123,2)
 col=[(150,184,199),(183,199,212),(168,188,198),(103,130,156),(203,198,181),(227,222,215),(203,210,210)][rng.integers(7)]
 if rng.random()<.78:d.rounded_rectangle((a,b,a+W,b+H),9,col,outline=(75,94,117) if rng.random()<.36 else None,width=3)
 else:d.ellipse((a,b,a+W*.74,b+W*.74),fill=col)
save('bed.jpg',np.array(im)+rng.normal(size=(h,w,1))*3.4)
im=Image.new('RGB',(1280,720),'#141927');d=ImageDraw.Draw(im)
d.rectangle((0,0,1280,36),fill='#84173f')
d.rectangle((0,36,1280,79),fill='#561930')
d.rectangle((0,79,238,720),fill='#1d2232')
d.rectangle((1067,79,1280,720),fill='#212538')
d.rectangle((0,681,1280,720),fill='#1b3968')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
d.text((24,10),"STUDIO      /      SCRIPT EDITOR",font=font,fill='white')
for j in range(3):d.ellipse((1255-j*25,12,1266-j*25,23),fill=['#ff767e','#f3c26c','#2accd3'][j])
for n,offset in enumerate([20,265,1088]):
 for i in range(26):
  y0=95+i*22
  x0=offset+int(rng.integers(4))*[9,28,5][n]
  if n==1 and i==5:d.rectangle((245,y0-7,1067,y0+16),fill='#2c3457')
  for j in range(2 if n!=1 else int(rng.integers(3,10))):
   L=int(rng.integers(13,64))
   d.rounded_rectangle((x0,y0,x0+L,y0+6),3,fill=['#409aa7','#eee4ff','#ffd499','#cfaef1','#d03e7e'][rng.integers(5)])
   x0+=L+int(rng.integers(6,27))
for j in range(14):d.rounded_rectangle((410+j*34,687,431+j*34,709),5,fill=['#e27389','#59cee0','#9cbfff','#fedf82'][j%4])
im.save('screen.png')
im=Image.new('RGB',(611,886),'#95b522');d=ImageDraw.Draw(im)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',33)
d.rectangle((14,16,597,90),fill='#ece7c7');d.text((66,33),'ENGLISH ALPHABET',fill='#388457',font=F)
for i in range(26):
 X=17+i%5*116;Y=103+i//5*127
 d.rectangle((X,Y,X+112,Y+123),fill=['#fbf2bf','#fbe3c2','#ebe6ff','#e1efda'][i%4])
 d.text((X+9,Y+7),chr(65+i)+chr(97+i),font=F,fill=['#9d362c','#265360','#4e4699'][i%3])
 for j in range(3):
  x1=X+47+int(rng.uniform(-27,28));y1=Y+81+int(rng.uniform(-23,11))
  d.ellipse((x1,y1,x1+23,y1+23),fill=['#e49634','#cb6571','#64adad'][(i+j)%3])
im.save('poster.png')

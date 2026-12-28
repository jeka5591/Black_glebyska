from pathlib import Path
import numpy as np, random, math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import os
os.chdir(Path(__file__).parent)
rng=np.random.default_rng(44);random.seed(118)
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans'
fonts={}
def font(n,b=True):
 if (n,b) not in fonts:fonts[n,b]=ImageFont.truetype(fontpath+('-Bold' if b else '')+'.ttf',int(n))
 return fonts[n,b]
def txt(x,y,s,n,color='#232124',b=True,anchor="mm"):
 d.text((x,y),s,font=font(n,b),anchor=anchor,fill=color)
def slot(w,h,c='#f4f3ec'):
 global im,d
 im=Image.new("RGB",(w,h),c);d=ImageDraw.Draw(im)
def box(x,y,w,h,c):d.rectangle((x,y,x+w,y+h),fill=c)
def line(a,b,c,k=2):d.line([a,b],c,width=k)
def spot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def speck(a,scale):
 h,w=a.shape[:2];return np.asarray(Image.fromarray(rng.normal(size=(max(2,h//scale),max(2,w//scale))).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
def save(name,n=0):
 a=np.asarray(im).astype('f')
 if n:a+=(speck(a,1)*.84+speck(a,11)*.4+speck(a,37)*.32)[:,:,None]*n
 Image.fromarray(np.uint8(a.clip(0,255))).save(name,quality=95)
def maps(name,w,h,c,r,type):
 a=np.zeros((h,w,3),'f')+np.float32(c);grain=speck(a,1);a2=speck(a,2);a3=speck(a,4);b=speck(a,37);g=speck(a,145)
 Y,X=np.mgrid[:h,:w].astype('f')
 if type=='metal':
  lines=np.array(Image.fromarray(rng.normal(size=(h//66,w)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
  v=lines*6+grain*3+a2*1.1+b*4+g*1.41
  z=lines*.31+grain*.08;rough=r+lines*9+grain*6+g*6+b*7
 if type=='wall':
  specks=np.clip((grain+a2+a3-3.78)*.42,0,1)
  scuff=np.exp(-((Y/h-.907)/.087)**2)*np.minimum(.18+np.maximum(0,(b+g)*.21),1)
  v=grain*2.7+a2*1.2+g*3.4+b*2.1-specks*24-scuff*48
  z=a2*.26+grain*.13-specks*.18;rough=r+grain*6+g*5+scuff*32
 if type=='floor':
  stones=np.clip((a2+a3)*.51,-1,1)
  v=stones*21+a3*6+a2*8+grain*12+g*6+b*4
  rough=r+v*.45;z=(stones*.6+grain*.41)*.38
 def output(arr,ext):Image.fromarray(np.uint8(arr.clip(0,255))).save(name+ext+'.jpg',quality=92)
 output(a+v[:,:,None],'');output(rough,'_r')
 gy,gx=np.gradient(z)
 N=np.stack((-gx,gy,np.ones_like(z)*2.1),2);output(127.5+127.5*N/np.linalg.norm(N,axis=2,keepdims=True),'_n')
maps('wall',736,1600,(183,187,185),97,'wall')
maps('brushed',512,2048,(150,149,139),102,'metal')
maps('floor',1024,1024,(102,89,78),148,'floor')
# directory board, original artwork
slot(1536,1450,'#e1dbd0')
white='#faf9f2';ink='#292e33';blue='#15345d';red='#bd2e20'
def blocks(x,y,w,h,n,c):
 for j in range(n):
  box(x,y+h*j/n,random.randint(int(w*.60),int(w*.995)),max(1,h/n*.43),c)
def card(col,row,bg,fg,title,desc,type):
 x=col*384+4;y=row*286+3
 box(x,y,376,280,bg)
 txt(x+187,y+27,title,27,fg)
 txt(x+188,y+239,desc,17,fg,False)
 line((x+15,y+51),(x+360,y+51),fg)
 if type=='tower':
  for j in range(5):
   h=random.randint(55,131)
   box(x+15+j*68,y+205-h,63,h,random.choice(['#f8eabd','#7e94a3','#84705d']))
   for q in range(3):
    for k in range(h//20):box(x+22+j*68+q*18,y+215-h+19*k,12,10,random.choice(['#fdf7ca',blue]))
 elif type=='car':
  for j in range(2):
   xx=x+5+j*153;yy=y+90+j*36
   d.polygon([(xx+11,yy+58),(xx+31,yy+23),(xx+78,yy+8),(xx+120,yy+6),(xx+161,yy+30),(xx+201,yy+48),(xx+213,yy+67),(xx+193,yy+78),(xx+2,yy+79)],fill=('#abaaad','#292c32')[j],outline='white',width=2)
   d.polygon([(xx+50,yy+33),(xx+81,yy+12),(xx+120,yy+11),(xx+143,yy+31)],fill='#586474')
   box(xx+186,yy+51,15,7,white)
   for i in [51,170]:
    spot(xx+i,yy+71,20,'#15141c');spot(xx+i,yy+71,12,'#8e9296');spot(xx+i,yy+71,6,'#494c4e')
 elif type=='sale':
  box(x+18,y+70,340,143,fg)
  txt(x+186,y+140,'−'+str(random.choice([15,20,25,30,40]))+'%',76,bg)
 elif type=='rings':
  for j in range(2):d.ellipse((x+50+88*j,y+67,x+215+88*j,y+207),outline='#e3b15b',width=14)
  d.polygon([(x+222,y+62),(x+246,y+41),(x+270,y+62),(x+246,y+86)],white)
 elif type=='house':
  box(x+218,y+77,126,133,'#a89171')
  box(x+232,y+88,100,120,'#472e21');spot(x+319,y+155,5,'#dfba70')
  blocks(x+20,y+79,169,112,12,fg)
 else:
  blocks(x+15,y+65,342,59,8,fg);box(x+15,y+128,340,3,fg)
  blocks(x+17,y+145,155,56,7,fg);blocks(x+187,y+145,171,56,7,fg)
 for i in range(18):
  box(x+16+19*i,y+261,random.randint(6,17),5,fg)
palette=[
 (ink,'#edc767','НОВЫЙ СЕЗОН','ВЕЧЕРНИЙ СЕАНС   •   18.00','tower'),(red,white,'7 КАРАТ','ЮВЕЛИРНЫЙ САЛОН','rings'),('#f2e9dd',ink,'ОТДЕЛКА ДОМА','ОКНА  •  ДВЕРИ  •  ПОЛЫ','house'),(blue,white,'ЗИМНИЙ ГОРОД','ЛЕДОВАЯ ПЛОЩАДКА','tower'),
 (blue,white,'СЕРВИС ПЛЮС','РЕМОНТ БЫТОВОЙ ТЕХНИКИ','text'),(white,'#72982f','ЭОС  МАТРАСЫ','ЗИМНЯЯ РАСПРОДАЖА','sale'),('#20242c',white,'МирИнтерКарс','ЛУЧШИЕ АВТО ДЛЯ ВАС','car'),('#c1371c','#fdeb7c','АВТОШКОЛА','ЗАПИСЬ НА ОБУЧЕНИЕ','text'),
 ('#edc658',ink,'СТАЛЬНЫЕ ДВЕРИ','РАБОТАЕМ БЕЗ ВЫХОДНЫХ','house'),('#efece4',red,'МЕДИЦИНА','СЕМЕЙНЫЙ ЦЕНТР','text'),('#527db4',white,'ЧИСТАЯ ВОДА','ПРИВЕЗЁМ ЗАВТРА','sale'),(white,'#343467','НОВЫЙ ДОМ','КВАРТИРЫ ОТ ЗАСТРОЙЩИКА','tower'),
 ('#efe7dc',red,'РАССРОЧКА','БЕЗ ПЕРЕПЛАТЫ','text'),('#af784e',white,'ТВОЙ ИНТЕРЬЕР','МЕБЕЛЬ ПОД ЗАКАЗ','house'),('#292e4a','#d2c477','ЧИСТЫЙ ГОРОД','УСЛУГИ И РЕМОНТ','text'),(blue,white,'СУПЕРЦЕНА','ПРЕДЛОЖЕНИЕ МЕСЯЦА','sale'),
 ('#b91f21',white,'НАШ РАЙОН','НОВОСТИ И СОБЫТИЯ','text'),('#fff3d4','#a92d27','ДОСТАВКА ЕДЫ','ДОСТАВИМ ДО ДВЕРИ','sale'),('#e9e9e5','#152032','ОБЪЯВЛЕНИЯ','УСЛУГИ МАСТЕРА','text'),('#e5e5e0','#49494c','ВОЗЬМЁМ В АРЕНДУ','ДОЛГОСРОЧНАЯ АРЕНДА','text')]
for i,c in enumerate(palette):card(i%4,i//4,*c)
save('notices.jpg',4)
slot(640,392,white)
box(0,0,640,87,'#a71c18');box(0,280,640,112,'#a71c18')
txt(320,44,'ВНИМАНИЕ!',55,white);txt(320,309,'ВЕДЁТСЯ',39,white);txt(320,360,'ВИДЕОНАБЛЮДЕНИЕ',40,white)
d.polygon([(188,163),(297,101),(441,122),(442,165),(335,224),(226,219)],ink)
d.polygon([(192,159),(321,167),(343,223),(214,216)],'#44474a',white,width=3)
spot(260,189,25,white);spot(260,189,21,ink);spot(253,183,6,white)
line((371,210),(373,239),ink,15);line((372,239),(469,233),ink,15);box(454,200,25,64,ink)
save('cctv.jpg',3)
slot(768,1090,'#dddcd5')
txt(384,54,'ПРАВИЛА ПОЛЬЗОВАНИЯ ЛИФТОМ',35)
line((29,89),(741,89),ink,3)
rules=['Для вызова кабины нажмите кнопку на этажной площадке.','Перед входом убедитесь в наличии кабины.','Войдя в кабину, нажмите кнопку нужного этажа.','Не препятствуйте закрытию дверей.','При остановке кабины между этажами сохраняйте спокойствие.','Для связи с диспетчером нажмите кнопку с символом звонка.','Сообщите диспетчеру о случившемся и следуйте его указаниям.','При входе с детьми взрослые заходят в кабину первыми.','При выходе из кабины первыми выходят дети.','Не допускайте перегрузки кабины.','При пожаре пользуйтесь лестницей.']
for i,v in enumerate(rules):
 txt(25,126+i*66,str(i+1)+'. '+v,18,ink,False,'lm')
 line((25,154+i*66),(743,154+i*66),'#888581',1)
txt(362,851,'ЗАПРЕЩАЕТСЯ',28,'#773025');txt(352,895,'Самостоятельно открывать двери и выходить из кабины',19,ink)
box(25,938,718,119,'#d7b342');txt(381,974,'ПАССАЖИРСКИЙ ЛИФТ',25);txt(388,1023,'400 кг     •     5 человек',23)
save('rules.jpg',2)
slot(512,166,white);txt(255,35,'Сервис 24/7',38);txt(255,81,'Техническое обслуживание',20,ink,False);txt(255,121,'АВАРИЙНАЯ СЛУЖБА',23)
save('service.jpg',5)
# labels for faceplates
slot(1024,1280,'#a4a39c')
for j,label in enumerate(list(map(str,range(1,14)))+['Open','Close','Bell','Fan']):
 x=j%4*256+128;y=j//4*256+128
 if j<13:txt(x,y-9,label,99,'#1d1b19')
 elif label=='Bell':
  d.polygon([(x-65,y+44),(x-46,y+15),(x-42,y-28),(x-19,y-52),(x+18,y-52),(x+42,y-28),(x+46,y+15),(x+65,y+44)],'#fed22d')
  spot(x,y+54,12,'#fdcc1d');spot(x,y-51,13,'#fed22d')
 elif label in ['Open','Close']:
  line((x,y-56),(x,y+56),ink,7)
  for s in [-1,1]:
   p,q=(21,72) if label=='Open' else (72,21)
   d.line([(x+s*p,y-52),(x+s*q,y),(x+s*p,y+52),(x+s*p,y-52)],ink,width=11)
 else:
  spot(x,y,13,ink)
  for k in range(4):
   a=math.pi*k/2
   p=[(x+r*math.cos(a+v),y+r*math.sin(a+v)) for r,v in [(8,0),(66,0),(68,.25),(56,.62),(35,.8),(20,.52)]]
   d.polygon(p,ink)
save('buttons.jpg',6)
slot(640,1230,'#93938b')
txt(322,54,'Грузоподъёмность  400  кг',36,ink,False)
txt(316,108,'5   чел.',32);txt(320,173,'EAC',48)
d.arc((245,340,395,465),200,330,ink,8)
line((320,425),(376,353),ink,6);spot(320,425,10,ink)
txt(320,478,'K2',33)
d.line([(286,534),(256,562),(271,611),(313,662),(373,702),(399,671),(377,636),(345,652),(296,590),(315,569),(286,534)],ink,width=7)
for i in range(4):
 for j in range(3):
  for xx in (141,445):spot(xx+i*22,589+j*23,4,'#161718')
  spot(292+i*18,1148+j*18,4,'#161718')
a=np.asarray(im).astype('f')
grain=rng.normal(size=(1,640))*6+speck(a,1)*2+speck(a,62)*2
Image.fromarray(np.uint8(np.clip(a+grain[:,:,None],0,255))).save('info.jpg',quality=95)

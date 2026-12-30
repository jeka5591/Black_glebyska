"""Printed elements on the recessed panel. The running text is a neutral stand-in."""
import math,textwrap
import numpy as np
from PIL import Image,ImageFont,ImageDraw
import shaders as s
from shaders import noise,expand,ink,mask,ga,mix
def font(size,bold=False,serif=True):
 name=('Serif' if serif else 'Sans')+('-Bold' if bold else '-Regular')
 return ImageFont.truetype('/usr/share/fonts/truetype/liberation/Liberation'+name+'.ttf',size)
def stock(name,im,tint='eeeae0',density=.83):
 inkjet=s.blur(np.float32(im)/255,.45)
 fibers=noise(1)*2.65+noise(17)*1.6
 streaks=noise(6,231)
 fold=ga((s.x-.722-.007*s.y)/.008)*12
 paper=ink(tint)+expand(fibers+1.35*streaks-fold)
 pr=mix(paper,ink('29272b')+expand(2*fibers),inkjet*mask(density+noise(14,86)*.064+noise(238)*.087+noise(1)*.056))
 s.save(name,pr,95)
def letter():
 s.surface(896,1267,413)
 im,d=s.layer()
 def header(y,v,sz=20):d.text((448,y),v,226,font(sz,True),anchor='mt')
 header(54,'ПАМЯТКА',22)
 header(82,'о содержании общих помещений многоквартирного дома',20)
 paragraphs=[
 ('Уважаемые жильцы!',True),
 ('Просим вас бережно относиться к общему имуществу и поддерживать порядок на лестничных площадках. От этого зависит удобство всех жителей дома. Просим ознакомить с памяткой проживающих вместе с вами членов семьи.',False),
 ('Лестничные клетки и лифтовые холлы',True),
 ('Сохраняйте проходы свободными. Детские коляски, велосипеды, строительные материалы и коробки следует хранить в специально отведённых местах. Не оставляйте личные вещи перед дверями квартир, на лестницах и у лифта. Обеспечьте свободный доступ к пожарным шкафам, приборам учёта и инженерным коммуникациям.',False),
 ('При перевозке мебели следите за сохранностью стен и дверей. Не опирайте тяжёлые предметы на ограждения, остекление и створки лифта. Пользуйтесь кнопками управления согласно инструкции в кабине.',False),
 ('Не удерживайте двери лифта посторонними предметами. При неисправности свяжитесь с диспетчером. Сообщите номер подъезда, этаж и характер неисправности.',False),
 ('Порядок содержания общих помещений',True),
 ('Бытовые отходы выносите в закрытых пакетах. Не оставляйте их на площадках. Для крупногабаритных предметов и строительного мусора используйте предназначенные для этого площадки. После пользования загрузочным клапаном плотно закрывайте крышку.',False),
 ('Просим соблюдать тишину в вечерние и ночные часы. Уборка мест общего пользования проводится по графику. При выполнении работ обеспечьте сотрудникам возможность пройти к местам обслуживания.',False),
 ('Обнаружив повреждение светильников, доводчика, дверной ручки или инженерного оборудования, передайте заявку в обслуживающую организацию. Укажите место, где обнаружен дефект, и удобный способ обратной связи.',False),
 ('Не открывайте распределительные щиты и не проводите ремонт электрооборудования самостоятельно. Осмотр и обслуживание выполняют специалисты. Берегите установленное в подъезде оборудование.',False),
 ('Благодарим вас за внимание и помощь в поддержании порядка в нашем доме.',False)]
 lines=[]
 for words,bold in paragraphs:
  ft=font(19,bold)
  line=''
  for word in words.split():
   if line and d.textlength(line+' '+word,font=ft)>764:
    lines.append((line,ft,False));line=''
   line=(line+' '+word).strip()
  lines.append((line,ft,True))
 pitch=970/(len(lines)+.15*len(paragraphs))
 yy=130
 for line,ft,stop in lines:
  xp=62
  add=0 if stop else (764-d.textlength(line,font=ft))/max(1,line.count(' '))
  for word in line.split():
   d.text((xp,round(yy)),word,240,ft)
   xp+=d.textlength(word+' ',font=ft)+add
  yy+=pitch*(1.15 if stop else 1)
 d.text((823,1143),'Служба эксплуатации',164,font(16),anchor='rt')
 d.line([(614,1191),(775,1191)],129,1)
 d.line([(595,1189),(626,1157),(627,1187),(634,1173),(631,1198),(643,1169),(650,1182),(676,1171),(637,1191),(695,1187),(749,1193)],157,2)
 stock('Notice',im,'f2efe9',.71)
def chart(alt):
 s.surface(992,702,133+alt)
 im,d=s.layer()
 title='ГРАФИК УБОРКИ ЛЕСТНИЧНЫХ ПЛОЩАДОК' if not alt else 'ВЕДОМОСТЬ ПРОВЕРКИ ОБОРУДОВАНИЯ'
 d.text((491,55),title,239,font(21,True,False),anchor='mt')
 d.text((486,95),'Подъезд № ____          Этаж  13           Месяц __________________',197,font(16,False,False),anchor='mt')
 step=25
 for j in range(32):
  xi=162+j*step
  d.line([(xi,163),(xi,552)],158,1)
  if j<31:d.text((xi+12,181),str(j+1),215,font(12,False,False),anchor='mm')
 d.rectangle((31,162,938,552),outline=202,width=2)
 d.text((37,179),'Участок',197,font(15,True),anchor='lm')
 for j in range(9):
  yi=202+j*39
  d.line([(31,yi),(939,yi)],191,1)
  d.text((36,yi+10),['13 этаж','12 этаж','11 этаж','10 этаж','9 этаж','8 этаж','7 этаж','6 этаж','5 этаж'][j],214,font(15))
  for col in range(31):
   if (col+1+alt*4)%10 in (j,j+1):
    x=163+col*step
    d.rectangle((x,yi+1,x+23,yi+37),fill=98 if not alt else 73)
   elif col%6==2 and j%2==1:
    x=174+col*step
    d.line([(x-6,yi+19),(x,yi+26),(x+9,yi+10)],118,2)
 d.text((40,574),'Ответственный ___________________                         Проверено ____________________',183,font(16))
 d.text((40,622),'Отметка о выполнении работ',153,font(14))
 cx,cy=807,(109 if alt else 588)
 for rad in [63,58,47]:
  d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),outline=147,width=2)
 d.text((cx,cy-7),'ДОМОВАЯ',160,font(12,True),anchor='mm')
 d.text((cx,cy+8),'СЛУЖБА',149,font(12,True),anchor='mm')
 for t in range(32):
  px=cx+53*math.cos(t*math.tau/32)
  py=cy+53*math.sin(t*math.tau/32)
  d.line([(px,py),(px+1,py+1)],144,2)
 stock('Inspection' if alt else 'Schedule',im,'ebe6d9' if alt else 'eeeae0',.72)
def counter():
 s.surface(768,440,301)
 im,d=s.layer()
 d.text((26,221),'МЕРКУРИЙ    201',238,font(35,True,False))
 d.text((30,273),'230 В     5(60) А     50 Гц      1.0',219,font(24,False,False))
 d.text((355,324),'кВт·ч',229,font(21,True,False))
 d.text((40,398),'СЧЁТЧИК ЭЛЕКТРИЧЕСКОЙ ЭНЕРГИИ',198,font(14,True,False))
 d.ellipse((616,78,724,186),outline=218,width=3)
 d.text((670,131),'1',218,font(55,True,False),anchor='mm')
 for i in range(93):
  x=40+i*3
  d.line([(x,323),(x,380)],221,int(s.rand.integers(1,4)))
 stock('Meter',im,'c6c7bc',.96)
if __name__=='__main__':
 letter();chart(False);chart(True);counter()

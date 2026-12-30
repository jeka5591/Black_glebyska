"""Small-scale metal, painted panels, chalked plaster, reed and textile surfaces."""
def plaster_mat(label,tex,tone,scale=2.625):
 m=mat(label,tone,.665,0,tex,scale)
 # The painted walls share the same layer of roller stipple and plaster grain.
 if tex!='Stucco':
  n=m.node_tree.nodes
  tn=n.new('ShaderNodeTexImage');tn.location=(-735,-235)
  tn.image=bpy.data.images['StuccoN.jpg']
  nm=n.new('ShaderNodeNormalMap');nm.location=(-367,-236)
  nm.inputs['Strength'].default_value=.86
  m.node_tree.links.new(tn.outputs[0],nm.inputs['Color'])
  m.node_tree.links.new(nm.outputs[0],n['Principled BSDF'].inputs['Normal'])
 return m
def glazing(label,tone,amount,rough):
 m=mat(label,tone,rough,.18)
 p=m.node_tree.nodes['Principled BSDF']
 p.inputs['Alpha'].default_value=amount
 m.diffuse_color=(*m.diffuse_color[:3],amount)
 if hasattr(m,'surface_render_method'):m.surface_render_method='BLENDED'
 return m
stucco=plaster_mat('Штукатурка • слоновая кость','Stucco','dad3c4')
writing=plaster_mat('Стена • графит и зелёный маркер','Writing','dad3c4')
lime=plaster_mat('Побелка','Lime','e1e1dc')
warm=plaster_mat('Персиковая краска','Apricot','e8bfa2')
cement=plaster_mat('Цементная заделка','Cement','918b7d',1.597)
screed=mat('Холл • следы старого покрытия','90877a',.57,0,'Screed')
gallery=mat('Коридор • краска, сколы, выбоины','938d87',.6,0,'Gallery')
paving=mat('Цемент у мусоропровода','75695e',.76,0,'Pavement',1.15)
lino=mat('Линолеум под наборный паркет','b78451',.49,0,'Parquet',1.45)
chestnut=mat('Старая масляная краска','833f28',.33,0,'Pine',1.25)
marked=mat('ПК-13 • два трафарета и надписи','965332',.36,0,'Hydrant')
wine=mat('Тиснёный бордовый металл','451e1b',.228,.12,'Wine',1.06)
walnut=mat('Шпон ореха','875135',.34,0,'Walnut',1.27)
iron=mat('Тёмная порошковая краска','342d2a',.39,.16,'Iron',1.48)
zinc=mat('Оцинкованный кожух','97978e',.53,.61,'Zinc',.94)
fern=mat('Эмаль мусоропровода','27512a',.423,.28,'Fern',1.014)
milk=mat('Эмаль рамы','e1e2dd',.314,.09,'Porcelain',1.04)
liftgrey=mat('Двери шахты • серая эмаль','bebfbb',.33,.12,'Lift',1.23)
putty=mat('Щитовая сталь','827e77',.41,.2,'Switchgear',.86)
satin=mat('Шлифованная сталь','999996',.35,.76,'Steel',.43)
seal=mat('Уплотнитель','262320',.74)
gap=mat('Внутренняя полость','100f10',.89)
alloy=mat('Хромированная латунь','c0c3c0',.228,.87)
brass=mat('Латунь • патина','b99858',.315,.73)
gold=mat('Цифры на двери','ddbe72',.232,.68)
old=mat('Старая ручка • никель','a4a8a2',.37,.68)
bronze=mat('Тёмная бронза','745533',.36,.71)
rust=mat('Окисел','874230',.7)
ply=mat('Задир до дерева','c8a373',.68)
wood=mat('Скол морилки','75412a',.6)
dust=mat('След шпаклёвки','d5cab3',.79)
gypsum=mat('Засохшая краска','e2ded1',.73)
wear=mat('Истёртая эмаль','b4ab96',.68)
heel=mat('Царапины у порога','857c70',.59)
trim=mat('Крашеный плинтус','623f31',.5)
darktrim=mat('Глубина резьбы','321913',.37)
black=mat('Окрашенная труба','222222',.374,.28)
tar=mat('Битум на швах','17161b',.63)
cable=mat('Старая изоляция','d7cdb5',.48)
rim=mat('Серый пластик','a9a69c',.46)
closer=mat('Серый доводчик','63757c',.416,.23)
azure=mat('Кнопка счётчика','253f67',.31)
lcd=mat('Сине-голубой экран','2479dd',.33,0,emit='1573fe',glow=1.99)
lcdink=mat('Сегменты ЖК','11294d',.32,0,emit='123478',glow=.249)
led=mat('Контрольный диод','f64736',.34,0,emit='ff2414',glow=3.85)
off=mat('Диод • тёмный','702223',.34,.1)
opal=mat('Светильник • матовое стекло','fff5cf',.53,0,emit='fff0c8',glow=10.4)
pearl=mat('Светильник • опал','fcfcf6',.53,0,emit='f2f7ff',glow=6.9)
clear=glazing('Прозрачное стекло','819b9f',.123,.174)
matte=glazing('Полуматовое стекло','c8c8b9',.36,.46)
glassline=glazing('Полосы в стекле','827870',.48,.33)
rubber=mat('Резиновое основание','2a2423',.8)
sisal=mat('Рогожка • кромка','69392a',.71)
cotton=mat('Рогожка • нить','aa8866',.76)
tapes=glazing('Клейкая лента','dbd4a9',.39,.34)
paper=mat('Кромка бумаги','edeae1',.79)
pages={tag:mat(label,'efede3',.76,0,tag) for tag,label in [
 ('Schedule','График • передний лист'),('Inspection','Таблица • задний лист'),('Notice','Памятка жильцам'),('Meter','Панель счётчика')]}
rug={tag:mat('Коврик • '+label,tone,.81,0,tag) for tag,label,tone in [
 ('Rush','плетение','985632'),('Persia','узор','815137'),('Ocean','синий','172d57'),
 ('Emerald','зелёная клетка','255239'),('Charcoal','серая клетка','626157'),('Felt','войлок','715f52')]}

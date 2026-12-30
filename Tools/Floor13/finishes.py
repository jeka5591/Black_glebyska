"""Lacquer, brush enamel, patterned linoleum and doorstep textiles."""
import math
import numpy as np
from PIL import Image,ImageDraw
import shaders as s
from shaders import ink,noise,pbr,ga,mix,expand,mask,dings,blur,layer

def fire_print(base,grain,wear):
 """Trace the two PC-13 marks separately. Their stems have different widths."""
 x,y,h,w=s.x,s.y,s.h,s.w
 rng=s.rand
 def pt(u,v):
  return (round((.495+(u-260)*.00120)*w),round((.363+(v-461)*.0004)*h))
 def shape(items,tone,opacity=1,soft=.85,width=0):
  nonlocal base
  im,draw=layer()
  for path in items:
   pts=[pt(u,v) for u,v in path]
   if width:draw.line(pts,255,width,joint='curve')
   else:draw.polygon(pts,255)
  mark=np.float32(im)/255
  spill=blur(mark,soft*2.7)
  mark=mask(.86*blur(mark,soft)+.14*spill+.21*spill*grain)
  mark*=mask(1.02+.1*grain-.57*wear)
  base=mix(base,ink(tone)+expand(grain*4),mark*opacity)
 shape([[(67,303),(173,305),(176,425),(156,425),(154,322),(86,320),(86,422),(68,421)],
        [(162,372),(228,305),(247,308),(193,366),(233,429),(214,427),(170,378)],
        [(247,369),(309,372),(311,390),(247,386)],
        [(343,350),(362,332),(379,334),(379,447),(360,447),(361,360),(350,369)],
        [(403,358),(417,342),(435,341),(446,349),(449,377),(444,393),(438,395),(448,407),(449,434),(433,450),(405,451),(397,438),(398,425),(414,425),(421,434),(430,430),(430,407),(418,402),(418,388),(427,380),(427,361),(419,359),(413,368),(400,368)]],'d63b10',.94,1.9)
 shape([[(59,477),(161,473),(161,593),(141,595),(138,480),(97,480),(97,597),(68,598),(67,490)],
        [(154,540),(213,477),(228,496),(177,533),(245,582),(215,589)],
        [(249,518),(305,512),(307,530),(250,535)],
        [(335,496),(370,471),(361,563),(387,559),(387,573),(334,579),(334,567),(352,565),(354,497),(339,515)],
        [(403,484),(446,480),(421,527),(443,523),(461,537),(460,553),(450,563),(402,569),(402,552),(414,545),(415,564),(445,559),(444,527),(418,530),(417,523),(434,485),(417,488),(414,500),(404,503)]],'1e2132',.96,.68)
 shape([[(199,708),(196,758)],[(224,712),(197,738),(201,731),(216,756)],
        [(239,715),(240,756),(263,714),(259,760)],[(294,717),(289,711),(282,713),(276,722),(273,742),(277,752),(285,753),(294,748)],
        [(217,811),(223,800),(230,811)],[(242,811),(250,803),(249,815),(245,811),(249,808)]],'271f23',.95,.88,6)
 # Preserve broken graphite strokes above the paint without completing the illegible line.
 shape([[(99,171),(125,148),(136,165)],[(157,133),(148,182),(166,164)],[(187,142),(199,162),(193,191),(215,165)],
        [(275,207),(281,156),(298,156),(307,166),(296,180),(278,181)],
        [(330,160),(329,208),(343,202),(368,159)],[(386,165),(382,200),(407,214),(428,161)],
        [(452,152),(458,213)],[(213,273),(224,226)],[(238,226),(235,281)],[(254,255),(255,272)],[(276,224),(269,263),(279,274),(296,240)],
        [(294,229),(323,286)],[(287,262),(306,261)],[(354,237),(344,305)],[(369,242),(355,313),(373,277)]],'3c2925',.44,.68,2)
 shape([[(150,770),(157,785),(171,841)],[(405,650),(401,665),(414,667),(410,655)],[(410,713),(403,728)],[(104,762),(102,770)]],'f4dbaf',.84,.85,4)
 return base

def finish(tag,tone,rough,metal,amount,seed):
 fire=tag=='Hydrant'
 s.surface(1024,3072 if fire else 1024,seed)
 y,x=s.y,s.x
 grain=noise(1);spray=noise(2.4);dull=noise(33);felt=noise(9)
 brush=noise(1.3,124)*.67+noise(4,187)*.33
 cuts=dings(round(150*amount)*(3 if fire else 1),22,math.pi/2,.67)
 exposed=mask((.49*grain+.51*spray+.22*felt+.23*dull-1.96)*2.1)*min(amount,1.)
 streaks=noise(8,295)
 value=2.7*grain+1.54*spray+1.75*dull+felt*.86+amount*(2.5*dull+1.3*spray+3.1*brush+1.5*streaks)
 height=.028*grain+.035*spray+.019*felt+amount*(.055*brush+.029*spray+.12*dull-.18*cuts-.25*exposed)
 base=ink(tone)+expand(value)
 rr=rough+(.025*grain+.014*spray)+amount*(.052*dull+.028*felt+.02*brush+.18*cuts+.21*exposed)
 if tag in ('Walnut','Wine'):
  u=x+.0022*felt+.003*streaks+.007*dull+.013*noise(31,225)
  log=(np.sin(math.tau*(u*27+.29*noise(23,192)))+1)*.5
  scale=1 if tag=='Walnut' else .43
  base+=expand(scale*(log**3*9+6*noise(7,171)+2*brush))*[1,.76,.53]
 elif tag=='Hydrant':
  near=np.minimum.reduce([x,1-x,y*3,(1-y)*3])
  exposed+=mask((.27*grain+.33*spray+.44*felt+.16*dull+1.46*np.exp(-near/.038)-1.21)*3)*mask(1-near*12)
  base=ink(tone)+expand(.55*value+1.5*streaks+2.*noise(22,201))
  height*=.63
  rr=rough+(rr-rough)*.63
  base=fire_print(base,grain,exposed)
 elif tag=='Zinc':
  salt=mask(dull*.53+felt*.33+.32*spray+.1*grain-.16)
  base+=expand((.54*brush+.25*streaks)*16+7*felt)
  base=mix(base,ink('80563a')+expand(value),salt*.55*mask(streaks+.2))
  height+=.04*felt+.04*spray
 elif tag=='Pine':
  base=ink(tone)+expand(.54*value+brush*1.9+streaks*1.8)
  height*=.64
  rr=rough+(rr-rough)*.68
 elif tag in ('Lift','Porcelain'):
  br=mask(noise(13,87)*.38+.23*spray+.06*grain-.45)*.38
  base-=expand(br*25)
  rr-=br*.18
 elif tag=='Switchgear':
  rr+=.025*felt
  base=ink(tone)+expand(.62*value-mask(dull*.46+.23*felt-.48)*6)
 elif tag=='Steel':
  base+=expand(brush*16-7*dull)
  height+=.034*brush
  rr+=.033*brush
 elif tag=='Pavement':
  base+=expand(felt*11+grain*6+noise(2.7)*7+streaks*3)
  height+=.081*spray+.081*felt
 base=mix(base,ink('d3b88f')+expand(11*spray),mask(exposed+.41*amount*cuts)*(.43 if tag in ('Wine','Walnut','Steel','Lift') else .77))
 if tag in ('Lift','Porcelain','Switchgear','Pine','Hydrant','Wine','Walnut'):
  # Old lacquer has a comparatively smooth sheen despite the brush marks.
  rr=rough+(rr-rough)*.51
  height*=.72
 pbr(tag,base,mask(rr),height,metal)

def lino():
 s.surface(1280,1280,306)
 x,y=s.x,s.y
 grain=noise(1);dull=noise(97);fine=noise(3.6);coarse=noise(24)
 warp=.0025*coarse+.002*fine+.0007*grain
 u=x+warp;v=y+warp
 # Two-grain blocks in a worn, alternating parquet imitation.
 row=np.floor(x*4)+np.floor(y*4)
 cut=np.where(row%2<1,u,v)
 lines=np.minimum(np.abs((x*4+.50)%1-.50),np.abs((y*4+.5)%1-.50))
 grain1=np.where(row%2<1,noise(5,101),noise(101,5))
 border=ga(lines/.0052)+ga((((cut*16+.5)%1)-.5)/.013)
 scratch=dings(720,42,.73,1.9,1)
 l=grain*3.4+fine*3.35+dull*4.29+coarse*2.69+grain1*5.36+4*np.sin(math.tau*(cut*33+.09*grain1))
 base=ink('a97e56')+expand(l+3*np.cos(np.floor(cut*16)*13.2)-border*21+scratch*46)
 height=.021*grain+.022*fine+.054*grain1-.15*border-.11*scratch
 pbr('Parquet',base,.46+.071*dull+.022*fine+.29*scratch,height)
def matting(tag,a,b,c,seed):
 bamboo=tag=='Rush'
 checked=tag in ('Emerald','Charcoal')
 s.surface(1024,640,seed)
 x,y,w,h=s.x,s.y,s.w,s.h
 weave=noise(1)*7.5+noise(1,2.4)*7.1
 dust=noise(51)+.43*noise(6)
 t=math.tau
 if bamboo:
  # Terracotta strips, faded red stripes, paired blue/ochre cotton cross ties.
  q=y*45+.043*noise(57,16)
  bars=np.floor(q)%9
  sep=ga(((q%1)-.5)/.11)
  thread=mask(1.47-np.minimum((x*39)%1,1-(x*39)%1)*18)
  tint=mask((bars<2)*.61+(bars==6)*.18)
  tan=np.where(bars==5,1.,0.)
  tint=mask(tint+np.sin(np.floor(q)*2.315)*.13)
  base=mix(ink(a),ink(b),tint)
  base=mix(base,ink(c),tan*.68)
  base+=expand(weave*.66+7*dust+noise(45,1.5)*7-sep*38+thread*26)
  base=mix(base,ink('542f26'),mask((.019-np.minimum(y,1-y))*235)*.82)
  lev=.23*np.cos(q*t)+.18*thread+.006*weave+.035*dust
 else:
  binding=mask((.019-np.minimum.reduce([x,1-x,y*.65,(1-y)*.65]))*500)
  if checked:
   check=(np.floor(x*5)+np.floor(y*3))%2
   check=blur(check,2.1)
  elif tag=='Ocean':
   check=mask(.48+.25*np.sin(t*y*35)+.14*np.cos(t*9*x))
  elif tag=='Persia':
   X=abs((x*3)%1-.5);Y=abs((y*2)%1-.5)
   check=mask(.71*np.cos(31*np.sqrt(X*X+Y*Y))+.22*np.cos((X+Y)*68)+.17*noise(6)+.25)
   r=np.minimum.reduce([x,1-x,y*.66,(1-y)*.66])
   check=mask(check+ga((r-.048)/.014)*.71)
  else:check=mask(.47+.25*np.sin(t*y*14)+.13*dust)
  base=mix(ink(a),ink(b),check)
  base=mix(base,ink(c),binding)
  fiber=np.sin(x*206*t)*np.sin(y*106*t)
  base+=expand(weave+5*dust+fiber*9+5.4*noise(2.8))
  lev=.016*weave+.095*fiber+.136*noise(2.7)+.22*binding
 pbr(tag,base,None,lev)
if __name__=='__main__':
 for i,desc in enumerate([
  ('Hydrant','864125',.363,0,1.06),('Pine','783223',.33,0,1.36),('Lift','bebfbb',.331,.12,.43),('Porcelain','e1e2dd',.314,.09,.19),
  ('Switchgear','747474',.455,.2,.9),('Wine','3b191b',.195,.12,.29),('Walnut','875135',.34,0,.32),('Steel','999996',.35,.76,.46),
  ('Iron','342d2a',.388,.16,.68),('Fern','27512a',.423,.28,1.18),('Zinc','97978e',.53,.61,1.12),('Pavement','75695e',.76,0,.75)]):
  finish(*desc,79+i)
 lino()
 for i,entry in enumerate([('Rush','a0613c','7e2b23','876048'),('Ocean','142349','192e52','141a25'),('Persia','83452b','b68650','674627'),
           ('Emerald','245537','1c2526','334734'),('Charcoal','938e82','383335','443e36'),('Felt','655951','806855','4f4741')]):
  matting(*entry,149+i)

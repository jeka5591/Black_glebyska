"""Intercom. Local -Y toward visitor. Millimetre source dimensions."""
import bpy
from math import *
import os
D=os.path.abspath('comm')+os.sep
def mat(n,c,rough=.52,metal=.0,tex=None,emit=None):
 m=bpy.data.materials.new('Panel | '+n);m.use_nodes=True;m.use_backface_culling=True
 p=m.node_tree.nodes.get('Principled BSDF');nt=m.node_tree
 m.diffuse_color=p.inputs['Base Color'].default_value=tuple((a/255)**2.2 for a in c)+(1,)
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if tex:
  for norm in (True,False):
   t=nt.nodes.new('ShaderNodeTexImage');t.location=(-731,-275 if norm else 65)
   t.image=bpy.data.images.load(D+tex+('N' if norm else '')+'.png',check_existing=True)
   t.extension='EXTEND'
   if norm:
    t.image.colorspace_settings.name='Non-Color';k=nt.nodes.new('ShaderNodeNormalMap');k.location=(-319,-205)
    nt.links.new(t.outputs[0],k.inputs['Color']);nt.links.new(k.outputs[0],p.inputs['Normal'])
   else:
    nt.links.new(t.outputs[0],p.inputs['Base Color']);nt.nodes.active=t
 if emit:
  p.inputs['Emission Color'].default_value=emit[:3]+(1.,)
  p.inputs['Emission Strength'].default_value=emit[-1]
 return m
main=mat('Weathered graphite',(55,54,49),.59,.18,'metal')
grill=mat('Perforations',(40,40,37),.68,.22,'grille')
buttons=mat('Brushed alloy',(174,169,160),.42,.61,'caps')
dark=mat('Graphite trim',(31,30,28),.48,.3)
black=mat('Socket',(10,10,9),.61,.14)
reader=mat('Bakelite',(28,25,24),.4,.15)
rim=mat('Abraded edge',(92,86,75),.36,.62)
nickel=mat('Steel',(134,132,121),.39,.68)
smoke=mat('Smoked red acrylic',(63,9,13),.227,.19,emit=(.68,.013,.024,.20))
seg=mat('Idle segments',(79,15,19),.29,.19)
led=mat('Amber downlight',(255,174,56),.33,.06,emit=(1.,.352,.027,4.8))
red=mat('Red light pipe',(238,14,9),.22,.04,emit=(1.,.001,.011,4.6))
gasket=mat('Red diffuser',(126,8,7),.27,.1,emit=(1.,.001,.003,.44))
def geom(name,v,fs,m,uv=None,sm=False):
 me=bpy.data.meshes.new(name)
 me.from_pydata([(x*.001,-d*.001,z*.001)for x,z,d in v],[],fs)
 me.materials.append(m)
 if uv is not False:
  loc=me.uv_layers.new(name='Surface')
  coords=[uv(x,z) if uv else (.5+x/150,.5+z/274) for x,z,d in v]
  for l in me.loops:loc.data[l.index].uv=coords[l.vertex_index]
 if sm:
  for f in me.polygons:
   f.use_smooth=len(f.vertices)==4
 me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
def loft(n,rows,m,closed=True,uv=None,sm=True):
 N=len(rows[0]);f=[]
 for j in range(len(rows)-1):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N
   f.append((a,b,b+N,a+N))
 if closed:f.append(tuple(range((len(rows)-1)*N,len(rows)*N)))
 return geom(n,[v for row in rows for v in row],f,m,uv,sm)
def rr(x,z,w,h,r,d,N=3):
 return [(x+sx*(w*.5-r)+r*cos((i+j/N)*pi*.5),z+sz*(h*.5-r)+r*sin((i+j/N)*pi*.5),d)for i,(sx,sz)in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])for j in range(N+1)]
def panel(n,m,x,z,w,h,r,d,depth,bevel,uv=None,N=3):
 shape=[(0,d),(.0,d+depth-bevel),(.265*bevel,d+depth-.266*bevel),(bevel,d+depth)] if bevel else [(0,d),(0,d+depth)]
 rows=[rr(x,z,w-2*b,h-2*b,max(.12,r-b),y,N)for b,y in shape]
 return loft(n,rows,m,uv=uv)
def disk(n,m,x,z,curve,cap=False,N=48):
 return loft(n,[[(x+r*cos(a*tau/N),z+r*sin(a*tau/N),d)for a in range(N)]for r,d in curve],m,cap)
panel('Rubber gasket',black,0,0,150,274,6,.05,2,.61)
panel('Alloy chassis',dark,0,0,148.4,272.6,6,1.43,7.68,1.2)
panel('Cast edge',rim,0,0,147,271,5.6,7.6,2.4,.69)
panel('Front plate',main,0,0,146.8,270.8,5.4,9.12,5.25,2.58)
# A single cast cowl with curved underside. The low left cheek blends up into the grille.
def hoodrow(d,xscale,shift,ht):
 row=[]
 for i in range(45):
  u=i/44;x=-69+138*u
  row.append((x*xscale,35-62*(1-u)**2.67-4*u**4+shift,d))
 row+=[(69*xscale,ht-3,d),(68*xscale,ht-1,d),(66*xscale,ht,d),(-66*xscale,ht,d),(-68*xscale,ht-1,d),(-69*xscale,ht-3,d)]
 return row
rows=[hoodrow(14.03,1,-1,134),hoodrow(27,1,-1,134),hoodrow(33,.997,-.91,133.7),hoodrow(35.6,.982,-.51,132.9),hoodrow(36.8,.956,1,131.35)]
loft('Curved visor',rows,main)
loft('Visor lip',[hoodrow(33.03,.997,-.96,133.75),hoodrow(33.5,.996,-.94,133.69)],rim,False)
panel('Speaker border',dark,0,76.2,117.1,57.7,4.6,36.4,2.45,1.55)
panel('Speaker recess',black,0,76.2,110.5,50,2.4,38.44,.78,.42)
panel('Perforated speaker',grill,0,76.2,108.7,48.21,2.1,39.12,.34,.23,lambda x,z:(.5+x/109,.5+(z-76.2)/48.6))
panel('Display outer trim',rim,19.5,10.8,59,25.9,2.8,14.2,1.28,.6)
panel('Display inner trim',black,19.5,10.8,58.3,25.1,2.4,14.97,1.2,.65)
panel('Display lens',smoke,19.5,10.8,55.6,22.55,1.75,16,1.1,.62)
for j in range(4):
 x=.3+12.8*j
 for z in (4.41,10.8,17.19):panel('Inactive horizontal segment',seg,x,z,5.62,1.02,.47,17.08,.044,0,None,1)
 for z in (7.57,14):
  for s in (-1,1):panel('Inactive vertical segment',seg,x+3.49*s,z,1.04,4.95,.49,17.08,.044,0,None,1)
panel('LED cover',rim,34,32,14,3,.94,24,9,.68)
panel('Warm emitter',led,34,30.48,11.8,1.74,.65,25.08,7.82,.47)
for j,ch in enumerate('1234567890KC'):
 x=-21+(j%3)*26;z=-19-(j//3)*25.55
 panel('Recess '+ch,black,x,z,19.6,19.28,2.64,14.14,1.62,.76,N=2)
 panel('Key throat '+ch,dark,x,z,17.68,17.67,1.94,15.58,1.03,.5,N=2)
 loft('Key_'+ch,[rr(x,z,wh,wh,rad,d,3)for wh,rad,d in [(16.68,1.59,16.3),(16.68,1.59,18.19),(16.54,1.55,18.74),(15.51,1.35,19.54),(14.43,1.17,19.87),(13.28,1.09,19.94)]],buttons,True,lambda a,b:((j%3+.5+(a-x)/17.7)/3,(3-j//3+.5+(b-z)/17.7)/4))
def read(n,m,cr,cap=False):return disk(n,m,-51,-91,cr,cap,72)
read('Reader bezel',dark,[(20.5,14.2),(20.5,15.2),(20.22,16.6),(18.62,18.93),(17.92,19.28),(15.63,19.39)],True)
read('RFID edge',rim,[(19.57,17.65),(19.26,18.13)])
read('Ring diffuser',gasket,[(17.9,19.03),(17.72,20.78),(17.16,21.57),(13.95,21.57),(13.56,20.85),(13.5,19.1)])
read('Status light',red,[(17.39,21.26),(17.16,21.75),(16.63,21.96),(14.85,21.96),(14.19,21.82),(13.81,21.3)])
read('Reader inner seat',black,[(13.84,19.03),(13.84,20.75),(13.52,21.47),(12.48,21.47),(12.38,20.85)])
read('RFID sensor',reader,[(12.6,19.22),(12.62,20.27),(12.24,21.24),(11.72,21.46),(7,21.77),(1,21.91)],True)
for x,z,d in [(-61,118,36.8),(61,118,36.8),(-62,-124.9,14.37),(62,-124.9,14.37)]:
 disk('Fastener seat',black,x,z,[(3.7,d-.24),(3.68,d+.2),(3.2,d+.51)],True,24)
 disk('Security screw',rim,x,z,[(3.05,d+.29),(2.98,d+.56),(2.55,d+.87),(1.4,d+1.01)],True,24)
 disk('Socket',black,x,z,[(1.36,d+.86),(1.26,d+1.04)],True,6)
 disk('Pin',dark,x,z,[(.41,d+1),(.37,d+1.12)],True,8)
for j in range(5):disk('Microphone',black,-5+j*2.58,-122.6,[(.875,14.28),(.816,14.405)],True,10)
# Raised worn lettering on the casting, like the bright bare alloy on the reference.
logo=mat('Brushed lettering',(207,209,204),.36,.51)
def emboss(points,holes=[]):
 from mathutils.geometry import tessellate_polygon
 from mathutils import Vector
 loops=[points]+holes
 pts=[p for loop in loops for p in loop]
 tris=tessellate_polygon([[Vector((x,z,0)) for x,z in loop]for loop in loops])
 out=[]
 for a,b,c in tris:
  xa,za=pts[a];xb,zb=pts[b];xc,zc=pts[c]
  out.append([a,b,c] if (xb-xa)*(zc-za)>(zb-za)*(xc-xa) else [c,b,a])
 geom('Maker mark',[(x,z,36.99)for x,z in pts],out,logo)
shapes=[
 ([(.98,.93),(.8,1),(.4,1),(.17,.91),(.04,.74),(0,.5),(.04,.24),(.2,.07),(.4,0),(.8,0),(.99,.08),(.94,.27),(.75,.2),(.44,.2),(.31,.26),(.24,.38),(.24,.62),(.31,.74),(.44,.81),(.75,.81),(.94,.74)],[]),
 ([(0,1),(.29,1),(.52,.61),(.75,1),(1,1),(.63,.39),(.63,0),(.38,0),(.38,.39)],[]),
 ([(0,1),(.9,1),(.9,.8),(.24,.8),(.24,.58),(.82,.58),(.82,.37),(.24,.37),(.24,0),(0,0)],[]),
 ([(0,1),(.63,1),(.81,.95),(.91,.83),(.91,.65),(.84,.55),(.68,.46),(1,0),(.73,0),(.46,.395),(.24,.395),(.24,0),(0,0)], [[(.24,.81),(.24,.585),(.56,.585),(.66,.64),(.66,.76),(.57,.81)]]),
 ([(-.02,0),(.36,1),(.66,1),(1.05,0),(.78,0),(.7,.19),(.31,.19),(.24,0)], [[(.38,.38),(.64,.38),(.505,.78)]]),
 ([(0,1),(.25,1),(.25,.205),(.87,.205),(.87,0),(0,0)],[])]
for i,(poly,cut)in enumerate(shapes):
 def pointstrip(poly):return [(-43.8+i*15+x*12.6,108.1+z*14.3) for x,z in poly]
 emboss(pointstrip(poly),[pointstrip(h) for h in cut])

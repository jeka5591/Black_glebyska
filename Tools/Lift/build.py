import os,bpy, mathutils, sys, numpy as np
from pathlib import Path
from mathutils import Vector as P,Matrix,Quaternion
from math import *
D=Path(__file__).parent.resolve()
os.chdir(D)
O=D/'output'
O.mkdir(parents=True,exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Кабина 400 кг'
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.max_bounces=5
sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True
sc.render.resolution_percentage=100
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Medium High Contrast"
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.world=bpy.data.worlds.new('Ambient');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.105,.121,.158,1.)
def group(n):
 global coll
 coll=bpy.data.collections.new(n);sc.collection.children.link(coll)
 bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[n]
def add(o):coll.objects.link(o);return o
def col(s):return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(s))+(1.,)
def mat(name,s,r=.58,metal=0,emit=None,glow=0,tex=None,maps=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=col(s)
 n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF']
 p.inputs['Base Color'].default_value=m.diffuse_color
 p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
 if emit:p.inputs['Emission Color'].default_value=col(emit);p.inputs['Emission Strength'].default_value=glow
 if tex:
  for i,suf in enumerate(['','_r','_n'] if maps else ['']):
   t=n.new('ShaderNodeTexImage');t.location=(-744,404-i*340)
   t.image=bpy.data.images.load(str(D/(tex+suf+'.jpg')),check_existing=True)
   if i:t.image.colorspace_settings.name='Non-Color'
   if not i:l.new(t.outputs[0],p.inputs['Base Color']);n.active=t
   if i==1:l.new(t.outputs[0],p.inputs['Roughness'])
   if i==2:
    N=n.new('ShaderNodeNormalMap');N.location=(-356,-271);N.inputs['Strength'].default_value=.5
    l.new(t.outputs[0],N.inputs['Color']);l.new(N.outputs[0],p.inputs['Normal'])
 return m
wall=mat('Powder-coated steel','b7bbb9',.43,.27,tex='wall',maps=True)
floor=mat('Stone chip floor','6f6358',.56,0,tex='floor',maps=True)
brushed=mat('Brushed stainless steel','999992',.38,.71,tex='brushed',maps=True)
base=mat('Kickplate','3d4141',.41,.63)
black=mat('Apertures','0d1013',.73)
trim=mat('Trim','777774',.41,.68)
white=mat('Ceiling','b6b9b8',.43,.35)
alu=mat('Notice frame','c3c4c0',.46,.51)
chrome=mat('Turned chrome','b6b6ad',.203,.91)
rims=mat('Button rim','8c8d89',.31,.86)
mirror=mat('Polished mirror','e5efeb',.036,1)
glass=mat('Lens glass','141a22',.14,.24)
blue=mat('Blue LCD','10249a',.16,.11,'1027b6',.318)
led=mat('LED segments','abdfff',.25,0,'66bdff',4.3)
halo=mat('Floor 13 • blue halo','aedfff',.26,.08,'80cfff',2.55)
light=mat('Opal diffuser','eaf1f3',.34,0,'eff8ff',2.84)
ads=mat('Printed directory','efefef',.53,tex='notices')
warning=mat('CCTV caution','efeeee',.59,tex='cctv')
service=mat('Maintenance sticker','efeeee',.57,tex='service')
rules=mat('Instructions','deded3',.54,tex='rules')
keys=mat('Printed key legends','b6b5b4',.43,.43,tex='buttons')
info=mat('Operator legend','93938b',.42,.65,tex='info')
def mesh(n,v,fs,m,bev=0,uv=None,sm=False):
 me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(v)*.001,[],fs);me.materials.append(m);me.update()
 ob=add(bpy.data.objects.new(n,me))
 if sm or bev:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
 if uv is not None:
  at=me.uv_layers.new(name='Surface')
  coords=[uv[i]for f in fs for i in f] if len(uv)==len(v) else uv
  at.data.foreach_set('uv',np.asarray(coords,dtype='f').ravel())
 if bev:
  md=ob.modifiers.new('Sheet bends','BEVEL');md.width=bev*.001;md.segments=3;md.harden_normals=True
  nm=ob.modifiers.new('Weighted normals','WEIGHTED_NORMAL');nm.keep_sharp=True
 return ob
quad=[(0,0),(1,0),(1,1),(0,1)]
def box(n,x,y,z,w,d,h,m,b=0):
 v=[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 fs=[(3,2,1,0),(4,5,6,7)]+[(k,(k+1)%4,(k+1)%4+4,k+4)for k in range(4)]
 return mesh(n,v,fs,m,b,quad*6)
def surface(n,x,y,z,w,h,m,right=False):
 return mesh(n,[(x if right else x+w*(u-.5),y-w*(u-.5) if right else y,z+h*(v-.5))for u,v in quad],[(0,1,2,3)],m,0,quad)
def circle(N):return [tau*j/N for j in range(N)]
def disk(n,x,y,z,r,m,right=True,N=20,index=-1):
 pts=[];uv=[]
 for t in circle(N):
  u=cos(t);v=sin(t)
  pts.append((x if right else x+r*u,y-r*u if right else y,z+r*v))
  if index>=0:uv.append(((index%4+.5+.48*u)/4,(4-index//4+.5+.48*v)/5))
  else:uv.append((.5+.49*u,.5+.49*v))
 return mesh(n,pts,[(0,i,i+1)for i in range(1,N-1)],m,uv=uv)
def turned(n,x,y,z,rz,m,N=36):
 v=[(x-d,y-r*cos(t),z+r*sin(t)) for r,d in rz for t in circle(N)]
 fs=[]
 for j in range(len(rz)-1):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
 return mesh(n,v,fs,m,sm=True)
def ball(n,p,r,m,rot=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,location=P(p)*.001)
 ob=bpy.context.object;ob.scale=P(r)*.001;ob.name=n;ob.data.materials.append(m)
 ob.data.polygons.foreach_set('use_smooth',np.ones(len(ob.data.polygons),bool))
 if rot:ob.rotation_euler=rot
 return ob
group('01  ·  Floor')
box('Stone tile',0,0,-13,1052,1200,26,floor,1)
for x in [-520,520]:box('Floor trim',x,0,28,12,1200,56,base,1.3)
box('Rear floor trim',0,593,28,1032,13,56,base,1.3)
box('Sill',0,-576,2,881,52,5,trim,.7)
for y in (-596,-587,-575,-563,-555):box('Sill grooves',0,y,4.52,880,2.1,1,black,.33)
for x in [-396,0,396]:ball('Sill screw',(x,-570,4.7),(3.1,3.1,1.04),chrome)
group('02  ·  Rear')
box('Backing',0,616,1100,1052,8,2200,base)
for x,w in [(-402,245),(0,555),(402,245)]:
 box('Folded rear panel',x,606,1100,w,12,2200,wall,2.0)
for k in range(-31,32):
 for h in [2161,2178]:disk('Vent',k*16+(h==2161)*5,599.5,h,2.75,black,False,10)
group('03  ·  Side panels')
for s in [-1,1]:
 box('Joint',s*539,0,1100,6,1200,2200,base)
 for y1,y2 in [(-600,-208),(-208,208),(208,600)]:
  box('Folded side panel',s*531,(y1+y2)/2,1100,12,y2-y1-1.6,2200,wall,1.65)
 for i in range(68):
  for z in [2158,2176]:
   disk('Air vent',s*524.8,-568+16.8*i+6*(z==2158),z,2.71,black,True,9)
group('04  ·  Mirror')
box('Mirror rear',-520,1,1413,10,709,1185,black,2)
box('Mirror chamfer',-514,1,1413,5,706,1182,trim,1.9)
box('Mirror',-511.4,1,1413,4.5,700,1176,mirror,1.75)
group('05  ·  Notice board')
az=1469
box('Backing',0,594,az,800,12,785,trim,2)
box('White border',0,585,az,794,9,778,alu,1.8)
surface('Print sheet',0,579.8,az-11,755,710,ads)
for x in [-389,389]:box('Guide',x,578,az,18,14,768,alu,1.9)
for h,t in [(az+372,37),(az-378,21)]:box('Channel',0,578,h,796,16,t,alu,2.6)
for x in [-335,0,335]:
 for h in [az+371,az-376]:
  disk('Recess',x,569.68,h,4.7,black,False)
  ball('Rivet',(x,569.54,h),(3.75,1.62,3.75),chrome)
surface('Surveillance warning',1,598.9,2044,188,115,warning)
surface('Rules',524.55,209,1547,252,358,rules,True)
group('06  ·  Ceiling')
box('Ceiling liner',0,0,2206,1044,1194,12,white,1.5)
for n in [-1,1]:
 v=[];fs=[]
 for j in range(25):
  for k in range(3 if j%2==0 else 2):
   x=245*n+78*(k-1+.5*(j%2));y=39*(j-12)
   i=len(v)
   for dx,dy in [(0,-36.95),(36.95,0),(0,36.95),(-36.95,0)]:v.append((x+dx,y+dy,2198))
   fs.append((i+3,i+2,i+1,i))
 mesh('Diffuser A' if n<0 else 'Diffuser B',v,fs,light)
group('07  ·  CCTV')
x,y,z=-446,508,2144
ball('Housing',(x,y,z),(46,46,48),white)
for i in [0,1]:box('Mount',x,y,2180+i*13,91,92,11,white,4)
f=P((.45,-.665,-.67)).normalized();e=f.to_track_quat('Z','Y').to_euler()
for d,r,t,m in [(27,35,13,trim),(32,34,11,white),(40,30,6,black),(43,24,7,glass),(48,12,3,black)]:
 ball('Camera lens',P((x,y,z))+f*d,(r,r,t),m,e)
group('08  ·  Doors')
for s in [-1,1]:
 box('Jamb',s*480,-591,1025,90,35,2050,wall,2.8)
 box('Reveal',s*436,-608,1025,10,56,2050,trim,1.5)
 box('Door stop',s*2.35,-614,1025,4.7,15,2040,black,1.2)
box('Header',0,-589,2125,1050,43,150,wall,3)
box('Recess',0,-608,2047,896,54,10,base,1.6)
for s in [-1,1]:
 group('09  ·  Left door' if s<0 else '10  ·  Right door')
 box('Sliding door',s*220,-620,1023,435,28,2035,wall,2.0)
group('11  ·  Operating panel')
cy=-406
box('Panel seat',518,cy,1101,15,259,2198,base,1.7)
box('Intercom fascia',507,cy,1051,14,253,2100,brushed,2.5)
box('Upper rail',507,cy,2151,14,253,97,brushed,2.5)
box('Display surround',498,cy,1928,6,166,69,black,3.0)
box('Display',494.8,cy,1928,3,162.6,65.6,blue,1.45)
surface('Capacity and telephone',499.81,cy,1727,167,323,info,True)
surface('Electrician sticker',499.36,cy+48,2055,115,36,service,True)
surface('Service hours',499.73,cy+53,2144,119,38,service,True)
turned('Lock',500,cy-26,2070,[(10,0),(10,4),(8.3,6),(7.5,6)],chrome)
disk('Lock plug',493.91,cy-26,2070,7.6,trim)
box('Key slot',493.7,cy-26,2070,.3,2.4,9,black)
for y1,y2 in [(cy-92,cy+92)]:
 for y in (y1,y2):
  for h in [91,2119]:
   disk('Recess',499.8,y,h,3.4,black)
   disk('Bolt',499.5,y,h,2.8,trim)
for j,row in enumerate(['00100011111','01110010000','11011010000','11011011110','10001000001','00000000001','00000011110']):
 for i,c in enumerate(row):
  if c=='1':disk('Dot matrix pixels',493.09,cy+44-i*4.4,1941-j*4.4,1.79,led,True,9)
# Numbered stations, each movable individually
for j in range(17):
 group('Key_'+(str(j+1).zfill(2) if j<13 else ['open','close','bell','fan'][j-13]))
 if j<13:
  y=cy if j==0 else cy+(1-(j-1)%3)*77
  h=1066+51*((j-1)//3+1)
 else:y=cy+(77 if j<15 else -77);h=965 if j%2==1 else 907
 turned('Insulator',500,y,h,[(19.1,0),(19.1,1.3),(18,1.9),(16.4,1.9)],black,40)
 turned('Bezel',500,y,h,[(18.65,.6),(18.65,1.78),(18.07,2.7),(17.2,3.89),(16.24,4.5),(15.6,4.5),(14.6,4.1),(14.16,3.48)],chrome,48)
 turned('Halo',500,y,h,[(15.7,4.48),(15.4,4.77),(14.82,4.93),(13.8,4.77),(13.57,3.35)],halo if j==12 else base,48)
 turned('Push cap',500,y,h,[(13.74,2.38),(13.74,5.13),(13.6,5.66),(13.17,6.08),(12.48,6.34),(11.95,6.37)],rims,44)
 disk('Printed symbol',493.605,y,h,12.23,keys,True,44,j)
 if j<13:
  dots=['1','12','14','145','15','124','1245','125','24','245','1','12','14'][j]
  for t in dots:
   k=int(t)-1
   ball('Braille',(493.59,y+1.68-(k//3)*3.36,h-5.31-(k%3)*1.78),(.58,.68,.67),chrome)
exec(open('stage.py').read())

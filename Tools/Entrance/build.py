import os,sys,mathutils,bpy,bmesh,numpy as np,random
from math import *
from mathutils import Vector as P,Matrix
from pathlib import Path
D=os.path.dirname(os.path.abspath(__file__))+os.sep
O=os.path.abspath(os.path.join(D, '../../Models/Entrance'))+os.sep
os.makedirs(O,exist_ok=True)
os.chdir(D)
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Entrance'
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.max_bounces=5
sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=True
sc.render.resolution_percentage=100
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Medium High Contrast"
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
random.seed(123)
def group(name):
 col=bpy.data.collections.new(name);sc.collection.children.link(col)
 bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[name]
 return col
def col(s):return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(s))+(1.,)
def mat(name,s,r=.58,metal=0,emit=None,tex=(),normal=1,glow=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=col(s);m.use_backface_culling=True
 n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF']
 p.inputs['Base Color'].default_value=m.diffuse_color
 p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
 p.inputs['Specular IOR Level'].default_value=.382
 if emit:p.inputs['Emission Color'].default_value=col(emit);p.inputs['Emission Strength'].default_value=glow
 for i,file in enumerate(tex):
  if not file:continue
  t=n.new('ShaderNodeTexImage');t.location=(-724,382-i*326)
  t.image=bpy.data.images.load(D+file,check_existing=True)
  if i:t.image.colorspace_settings.name='Non-Color'
  if i==0:
   l.new(t.outputs[0],p.inputs['Base Color']);n.active=t
   if emit:l.new(t.outputs[0],p.inputs['Emission Color'])
  if i==1:l.new(t.outputs[0],p.inputs['Roughness'])
  if i==2:
   N=n.new('ShaderNodeNormalMap');N.location=(-356,-271);N.inputs['Strength'].default_value=normal
   l.new(t.outputs[0],N.inputs['Color']);l.new(N.outputs[0],p.inputs['Normal'])
 return m
def add(obj):bpy.context.collection.objects.link(obj);return obj
def mesh(name,verts,faces,m,uv=None,smooth=False,bev=0,seg=3):
 me=bpy.data.meshes.new(name)
 me.from_pydata(verts,[],faces);me.update()
 ob=add(bpy.data.objects.new(name,me))
 if m:me.materials.append(m)
 at=me.uv_layers.new(name='Surface')
 if uv is not None:coords=[uv[i]for f in faces for i in f]
 else:
  coords=[]
  for p,f in zip(me.polygons,faces):
   idx=max(range(3),key=lambda j:abs(p.normal[j]))
   a,b=[(1,2),(0,2),(0,1)][idx]
   for i in f:coords.append((verts[i][a]*2.33+.471,verts[i][b]*2.33+.133))
 at.data.foreach_set('uv',np.asarray(coords,dtype='f').ravel())
 if smooth or bev:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
 if bev:
  md=ob.modifiers.new('Rolled edge','BEVEL');md.width=bev;md.segments=seg;md.limit_method='ANGLE';md.angle_limit=.49;md.harden_normals=True
  nm=ob.modifiers.new('Face normals','WEIGHTED_NORMAL');nm.keep_sharp=True
 return ob
def rect(x,z,w,h,y):
 return [(x+u*w*.5,y,z+v*h*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
def bridge(j):return [(j+k,j+(k+1)%4,j+4+(k+1)%4,j+4+k) for k in range(4)]
def box(name,xyz,size,m,bev=0,back=False):
 x,y,z=xyz;w,d,h=size
 vt=rect(x,z,w,h,y+d*.5)+rect(x,z,w,h,y-d*.5)
 return mesh(name,vt,bridge(0)+[(4,5,6,7)]+([(3,2,1,0)] if back else []),m,bev=bev)
def ring(name,x,z,sections,m,bev=0):
 vt=[];fs=[]
 for j,(w,h,y) in enumerate(sections):
  vt+=rect(x,z,w,h,y)
  if j:fs+=bridge((j-1)*4)
 return mesh(name,vt,fs,m,bev=bev,seg=2)
def circles(n):return [tau*i/n for i in range(n)]
def tube(name,pts,rad,m,n=16,caps=True):
 pts=list(map(P,pts))
 vt=[];uv=[];fs=[];dist=0
 for i,p in enumerate(pts):
  v=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
  if not i:w=v.orthogonal().normalized()
  else:dist+=(p-pts[i-1]).length
  u=v.cross(w).normalized();w=u.cross(v)
  r=rad if isinstance(rad,(float,int)) else rad[i]
  for j,t in enumerate(circles(n)):
   vt.append(tuple(p+r*(w*cos(t)+u*sin(t))));uv.append((.07+.35*j/n,.11+dist*2.35))
  if i:
   for j in range(n):
    k=(i-1)*n;a=k+j;b=k+(j+1)%n;fs.append((a,b,b+n,a+n))
 if caps:fs.extend([tuple(range(n-1,-1,-1)),tuple(range(len(vt)-n,len(vt)))])
 ob=mesh(name,vt,fs,m,uv,True)
 if caps:
  for p in list(ob.data.polygons)[-2:]:p.use_smooth=False
 return ob
def coating(label):
 return mat('Enamel • '+label,'492e29',.43,.34,tex=('paint/'+label+'_color.jpg','paint/'+label+'_rough.png','paint/'+label+'_normal.png'))
frame=mat('Oxide • outer profiles','392723',.44,.43,tex=('oxide.jpg','patina.png','orange.png'))
seal=mat('EPDM gaskets','17141a',.698)
gap=mat('Shadow gap','0e0b0c',.97)
rim=mat('Burnished edge','705d54',.414,.73)
rubbed=mat('Hand-polished steel','403131',.34,.608,tex=('oxide.jpg','','orange.png'),normal=.61)
black=mat('Machined hardware','242023',.32,.68)
iron=mat('Sill | worn steel','544f48',.42,.735,tex=('','patina.png','orange.png'))
glass=mat('Wired glass | dawn','ffeccc',.32,.012,'fff8ee',('opalescent.png','','rolled.png'),normal=.61,glow=2.24)
wire=mat('Internal wire','897658',.58,.4,'b2a987',glow=.52)
jamb=group('01   |   Frame')
# Forward-facing reveal and mitred jambs, without a back panel
ring('Joint shadow',0,1.05,[(1.294,2.095,.015),(1.222,1.997,.015)],gap)
ring('Jamb',0,1.055,[(1.36,2.11,.021),(1.36,2.11,-.013),(1.354,2.104,-.018),(1.294,2.044,-.018),(1.281,2.031,-.007),(1.281,2.031,.011)],frame,.0017)
ring('Gasket',0,1.0485,[(1.281,2.045,.008),(1.274,2.038,-.004),(1.259,2.023,-.004),(1.259,2.023,.01)],seal,.0016)
ring('Perimeter seam',0,1.055,[(1.342,2.092,-.0182),(1.3396,2.0896,-.0182)],black)
box('Rebate',(-.269,.006,1.048),(.022,.014,2.021),seal,.0025)
box('Threshold',(0,-.021,.018),(1.283,.072,.036),iron,.003)
for y in [-.049,-.039,-.029,-.019]:box('Anti-slip rib',(0,y,.0365),(1.263,.0025,.0018),rim,.0006)
def slab(label,bounds,cutout=None):
 x0,x1,z0,z1=bounds;w=x1-x0;h=z1-z0;x=(x0+x1)/2;z=(z0+z1)/2
 # Faces only on player side and narrow turned edges.
 A=rect(x,z,w,h,.014);B=rect(x,z,w,h,.002);C=rect(x,z,w-.0038,h-.0038,0)
 mesh('Edge return',A+B+C,bridge(0)+bridge(4),frame,bev=.00053,seg=2)
 vt=C
 if cutout:vt+=rect(*cutout,0)
 mesh(label+' | steel skin',vt,bridge(0) if cutout else [(0,1,2,3)],coating(label),[((p[0]-x0)/w,(p[2]-z0)/h)for p in vt])
left=group('02   |   Fixed panel')
slab('left',(-.624,-.274,.042,2.055))
leaf=group('03   |   Door')
gx,gz=.187,1.605
slab('main',(-.263,.621,.042,2.055),(gx,gz,.265,.524))
box('Meeting stile',(-.258,-.002,1.0485),(.016,.01,2.01),frame,.0017)
box('Stile joint',(-.251,-.0056,1.0485),(.0018,.003,2.006),rubbed,.00065)
# three slim exposed portal hinge barrels 
for z in [.196,1.06,1.908]:
 for k in (-1,1):
  x=.626;y=-.018
  box('Weld lug',(x+.017*k,-.007-(k>0)*.009,z+.026*k),(.035,.015,.048),frame,.0023)
  tube('Barrel hinge',[(x,y,z+k*q)for q in [.001,.003,.048,.051,.052]], [.011,.0127,.0127,.0117,.0098],frame,24)
 tube('Pin',[(x,y,z-.003),(x,y,z+.003)],.0116,iron,20)
 tube('End cap',[(x,y,z+.052),(x,y,z+.054),(x,y,z+.055)],[.008,.0079,.0065],rubbed,20)
hardware=group('04   |   Pull')
xh,zh=-.177,1.092
# bent tube pull with short welded returns
for s in (-1,1):
 z=zh+s*.153
 tube('Pull socket',[(xh,-v,z) for v in [.0001,.0012,.0038,.0056,.0063]],[.028,.029,.0286,.026,.021],frame,40)
 tube('Collar',[(xh,-v,z) for v in [.004,.007,.009,.012]],[.02,.0195,.016,.015],rubbed,32)
 for e in (-1,1):
  xx=xh+e*.022
  tube('Cap screw',[(xx,-.004,z),(xx,-.006,z),(xx,-.007,z)],[.0038,.00375,.003],black,12)
  tube('Hex drive',[(xx,-.007,z),(xx,-.0072,z)],.00155,gap,6)
def pullend(sign):
 return [(xh,-.007,zh+sign*.153),(xh,-.03,zh+sign*.153)]+[(xh,-.04-.029*sin(t),zh+sign*(.124+.029*cos(t))) for t in np.linspace(0,pi/2,13)]
tube('Tubular pull',pullend(-1)+[(xh,-.069,zh+dz) for dz in [-.115,-.041,.034,.115]]+pullend(1)[::-1],.0138,rubbed,32,False)
win=group('05   |   Window')
ring('Welded window return',gx,gz,[(.283,.543,.001),(.283,.543,-.003),(.28,.54,-.007),(.266,.526,-.012),(.25,.51,-.012),(.24,.50,-.006),(.24,.50,.009)],frame,.0014)
ring('Glazing gasket',gx,gz,[(.241,.501,.007),(.241,.501,-.006),(.238,.498,-.008),(.231,.491,-.008),(.227,.487,-.003),(.227,.487,.008)],seal,.00064)
ring('Roll mark',gx,gz,[(.264,.524,-.01218),(.2627,.5227,-.01218)],rubbed)
mesh('Glass',rect(gx,gz,.24,.50,.007),[(0,1,2,3)],glass,[(0,0),(1,0),(1,1),(0,1)])
# Galvanized hexagonal reinforcement set just under the frosted face
wirework=set()
for j in range(-9,10):
 for i in range(-5,6):
  r=.027
  cx=i*1.5*r+.004;cz=(j+(i%2)*.5)*.045-.003
  a=[(round(cx+r*cos(t),6),round(cz+.045/sqrt(3)*sin(t),6)) for t in circles(6)]
  for b,c in zip(a,a[1:]+a[:1]):wirework.add(tuple(sorted((b,c))))
def clipped(x0,z0,x1,z1):
 t0=0.;t1=1.
 for s,t,m in [(x0,x1,.116),(z0,z1,.246)]:
  if s==t:
   if abs(s)>m:return None
  else:
   a,b=sorted([(-m-s)/(t-s),(m-s)/(t-s)])
   t0=max(t0,a);t1=min(t1,b)
 if t0+.001>=t1:return None
 return [(gx+x0+(x1-x0)*t,.00619,gz+z0+(z1-z0)*t)for t in (t0,t1)]
allpts=[];allfc=[]
for a,b in sorted(wirework):
 seg=clipped(*a,*b)
 if not seg:continue
 u,v=map(P,seg);d=(v-u).normalized();nor=d.cross(P((0,1,0)))
 off=len(allpts)
 for p in (u-d*.00025,v+d*.00025):
  for t in circles(5):allpts.append(tuple(p+.00059*(cos(t)*P((0,1,0))+sin(t)*nor)))
 for i in range(5):allfc.append([off+i,off+(i+1)%5,off+(i+1)%5+5,off+i+5])
mesh('Hexagonal wire',allpts,allfc,wire,smooth=True)
ic=group('06   |   Intercom')
loc=P((-.449,0,1.44))
if os.path.exists('domofon.py'):
 exec(open('domofon.py').read(),{})
 bpy.context.view_layer.update()
 for o in ic.objects:
  if o.parent==None:o.location+=loc
bpy.context.view_layer.update()
if 'save' in args:exec(open('save.py').read())
else:print('Use -- save to write model files')

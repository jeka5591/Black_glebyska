"""Entrance and lift landing. Blender +Z up, -Y towards the street. All sizes in metres."""
import sys,os,random,math,bpy,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as P,Matrix
from contextlib import contextmanager
from collections import defaultdict
D=Path(__file__).parent.resolve()
os.chdir(D)
OUT=Path(os.environ.get('MODEL_OUT',D.parent.parent/'Models/Entrance')).resolve()
OUT.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def run(name):
 src=D/(name+'.py')
 exec(compile(src.read_text(),str(src),'exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Entrance'
sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.max_bounces=6
sc.cycles.diffuse_bounces=4
sc.cycles.glossy_bounces=3
sc.cycles.sample_clamp_indirect=7
sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.027
sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.unit_settings.system='METRIC'
random.seed(492)
R=random.uniform
I=Matrix.Identity(4)
T=I.copy()
def turn(angle):return Matrix.Rotation(angle,4,'Z')
def shift(v):return Matrix.Translation(v)
@contextmanager
def local(x=0,y=0,z=0,a=0,rot=None):
 global T
 old=T
 T=T@shift((x,y,z))@(turn(a)if rot==None else rot)
 yield
 T=old
def color(code):
 def f(a):
  x=a/255.
  return pow((x+.055)/1.055,2.4) if x>.04045 else x/12.92
 return tuple(map(f,bytes.fromhex(code)))+(1.,)
units={}
def mat(name,s,r=.58,metal=0,tex='',unit=1,normal=1,emit='',glow=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=color(s);m.use_backface_culling=True
 m.roughness=r;m.metallic=metal
 units[m]=unit
 n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF']
 p.inputs['Base Color'].default_value=m.diffuse_color
 p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
 p.inputs['Specular IOR Level'].default_value=.412
 if emit:p.inputs['Emission Color'].default_value=color(emit);p.inputs['Emission Strength'].default_value=glow
 if tex:
  for i,suf in enumerate(['','M','N']):
   path=D/'maps'/(tex+suf+'.jpg')
   if not path.is_file():
    if not i:raise FileNotFoundError(path)
    continue
   t=n.new('ShaderNodeTexImage');t.location=(-735,416-i*322)
   t.image=bpy.data.images.load(str(path),check_existing=True)
   if i:t.image.colorspace_settings.name='Non-Color'
   if not i:
    l.new(t.outputs[0],p.inputs['Base Color']);n.active=t
    if emit:l.new(t.outputs[0],p.inputs['Emission Color'])
   if i==1:
    sep=n.new('ShaderNodeSeparateColor');sep.location=(-395,121)
    l.new(t.outputs[0],sep.inputs[0]);l.new(sep.outputs[1],p.inputs['Roughness']);l.new(sep.outputs[2],p.inputs['Metallic'])
   if i==2:
    N=n.new('ShaderNodeNormalMap');N.location=(-367,-236);N.inputs['Strength'].default_value=normal
    l.new(t.outputs[0],N.inputs['Color']);l.new(N.outputs[0],p.inputs['Normal'])
 return m
collections={}
parts={}
groups={}
origins={}
parents={}
objects={}
def group(name):
 global collection
 if name not in collections:
  c=bpy.data.collections.new(name)
  sc.collection.children.link(c)
  collections[name]=c
 collection=collections[name]
 return collection
def part(name,p=(0,0,0),parent=''):
 global buf
 if name not in parts:
  parts[name]={}
  groups[name]=collection
  origins[name]=T@P(p)
  if parent:parents[name]=parent
 buf=parts[name]
def mesh(v,f,m,uv=None,bev=0,seg=2,sm=False):
 """Batch geometry by edge profile, retaining face UVs and smoothing flags."""
 V,F,A,M,U,S=buf.setdefault((bev,seg),([],[],[],{},[],[]))
 q=len(V)
 vt=[tuple(T@P(i))for i in v]
 V.extend(vt)
 if isinstance(m,list):A.extend([M.setdefault(a,len(M)) for a in m])
 else:A.extend([M.setdefault(m,len(M))]*len(f))
 if isinstance(sm,list):S.extend(sm)
 else:S.extend([bool(sm or bev)]*len(f))
 for j,face in enumerate(f):
  F.append(tuple(q+i for i in face))
  if uv is not None:
   U.extend([uv[i]for i in face])
  else:
   a,b,c=[P(vt[i]) for i in face[:3]]
   normal=(b-a).cross(c-a)
   k=max(range(3),key=lambda k:abs(normal[k]))
   u,t=[(1,2),(0,2),(0,1)][k]
   size=units[m[j] if isinstance(m,list) else m]
   U.extend([(vt[i][u]/size+.392,vt[i][t]/size+.163)for i in face])
def rect(x,z,w,h,y):
 return [(x+u*w*.5,y,z+v*h*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
def bridge(j,n=4):
 return [(j+k,j+(k+1)%n,j+n+(k+1)%n,j+n+k) for k in range(n)]
UV=[(0,0),(1,0),(1,1),(0,1)]
def flat(x,z,w,h,y,m,uv=None,reverse=False):
 mesh(rect(x,z,w,h,y),[(3,2,1,0) if reverse else (0,1,2,3)],m,uv)
def box(xyz,size,m,bev=0,seg=2,uv=None):
 x,y,z=xyz;w,d,h=size
 vt=rect(x,z,w,h,y+d*.5)+rect(x,z,w,h,y-d*.5)
 mesh(vt,bridge(0)+[(4,5,6,7),(3,2,1,0)],m,uv,bev,seg)
def block(x1,x2,y1,y2,z1,z2,m,bev=0,seg=2):
 box(((x1+x2)/2,(y1+y2)/2,(z1+z2)/2),(x2-x1,y2-y1,z2-z1),m,bev,seg)
def ring(x,z,sections,m,bev=0,closed=False):
 vt=[];fs=[]
 if closed:sections=sections+[sections[0]]
 for j,(w,h,y) in enumerate(sections):
  vt+=rect(x,z,w,h,y)
  if j:fs+=bridge((j-1)*4)
 mesh(vt,fs,m,bev=bev)
def circles(n):return [tau*i/n for i in range(n)]
def tube(pts,rad,m,n=12,caps=True):
 pts=list(map(P,pts))
 vt=[];uv=[];fs=[];dist=0
 for i,p in enumerate(pts):
  v=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
  if not i:w=v.orthogonal().normalized()
  else:dist+=(p-pts[i-1]).length
  u=v.cross(w).normalized();w=u.cross(v)
  r=rad if isinstance(rad,(float,int)) else rad[i]
  for j,t in enumerate(circles(n)):
   vt.append(tuple(p+r*(w*cos(t)+u*sin(t))));uv.append((.33+pts[0].x+j/n*tau*r/units[m],.21+pts[0].y+dist/units[m]))
  if i:fs+=bridge((i-1)*n,n)
 smooth=[True]*len(fs)
 if caps:
  fs.extend([tuple(range(n-1,-1,-1)),tuple(range(len(vt)-n,len(vt)))])
  smooth.extend([False,False])
 mesh(vt,fs,m,uv,sm=smooth)
def rod(a,b,r,m,n=12):tube([a,b],r,m,n)
def disc(x,y,z,r,depth,m,n=24):
 rod((x,y,z),(x,y-depth,z),r,m,n)
def lathe(x,z,profile,m,n=24):
 tube([(x,y,z)for y,r in profile],[r for y,r in profile],m,n)
def screw(x,y,z,r=.0035,m=None):
 m=m or alloy
 lathe(x,z,[(y,r*.9),(y-r*.19,r),(y-r*.32,r*.91),(y-r*.4,r*.61)],m,12)
 with local(x,y-r*.41,z,rot=Matrix.Rotation(R(0,pi),4,'Y')):
  box((0,0,0),(r*1.35,r*.11,r*.185),gap)
  box((0,0,0),(r*.185,r*.11,r*1.35),gap)
def buildmesh():
 bpy.ops.object.select_all(action='DESELECT')
 for name,subparts in parts.items():
  for (bev,seg),(v,f,ids,mats,uv,smooth) in subparts.items():
   if not f:continue
   me=bpy.data.meshes.new(name)
   me.from_pydata(v,[],f)
   for m in mats:me.materials.append(m)
   me.polygons.foreach_set('material_index',np.asarray(ids,np.int32))
   me.polygons.foreach_set('use_smooth',np.asarray(smooth,bool))
   at=me.uv_layers.new(name='Surface')
   at.data.foreach_set('uv',np.asarray(uv,'f').ravel())
   me.update()
   ob=bpy.data.objects.new(name,me);groups[name].objects.link(ob)
   if bev:
    md=ob.modifiers.new('Rolled edge','BEVEL');md.width=bev;md.segments=seg;md.limit_method='ANGLE';md.angle_limit=.49;md.harden_normals=True
    nm=ob.modifiers.new('Face normals','WEIGHTED_NORMAL');nm.keep_sharp=True
   objects.setdefault(name,[]).append(ob)
def apply():
 buildmesh()
 ic=group('03 · CYFRAL')
 bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[ic.name]
 exec(compile(Path('domofon.py').read_text(),'domofon.py','exec'),{})
 for ob in ic.objects:
  ob.data.transform(shift(icloc)@Matrix.Diagonal((.847,.907,.847,1.)))
  n=ob.name if ob.name.startswith('Key_') else 'Intercom'
  if n!='Intercom':
   origins[n]=sum(map(P,ob.bound_box),P())/8
   parents[n]='Intercom'
  objects.setdefault(n,[]).append(ob)
 origins['Intercom']=P(icloc)
 bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection
 bpy.ops.object.select_all(action='SELECT')
 bpy.context.view_layer.objects.active=objects['Leaf'][0]
 bpy.ops.object.convert(target='MESH')
 bpy.ops.object.select_all(action='DESELECT')
 for name,objs in objects.items():
  ob=objs[0]
  if len(objs)>1:
   for item in objs:item.select_set(True)
   bpy.context.view_layer.objects.active=ob
   bpy.ops.object.join();ob.select_set(False)
  ob.name=name;ob.data.name=name+' mesh'
  ob.data.transform(shift(-origins[name]));ob.location=origins[name]
  ob.data.update()
  objects[name]=ob
 for child,parent in parents.items():
  obj=objects[child];obj.parent=objects[parent]
  obj.location=origins[child]-origins[parent]
 bpy.context.view_layer.update()
 print('Geometry in scene',len(objects),sum(len(o.data.polygons)for o in objects.values()),flush=True)
run('palette')
run('door')
if 'module' not in args:
 run('exterior')
 run('landing')
 run('postboxes')
apply()
if 'module' not in args:run('cabin')
run('light')
if 'save' in args:run('save')

"""Generate one static, full-scale 3D figure in Blender, in an otherwise empty file."""
import bpy, mathutils, sys, os, numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as P, Matrix
D=Path(__file__).resolve().parent
os.chdir(D)
OUT=Path(os.environ.get('MODEL_OUT',D/'output')).resolve()
OUT.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Amber • street portrait'
sc.unit_settings.system='METRIC'
def group(name):
 global active
 active=bpy.data.collections.new(name)
 sc.collection.children.link(active)
def linear(code):
 q=np.array(list(bytes.fromhex(code.lstrip('#'))))/255
 return tuple(np.where(q<.04045,q/12.92,((q+.055)/1.055)**2.4))+(1.,)
def mat(name,code,roughness=.5,metal=0,fuzz=0,noise=0,sss=0,tex=None):
 m=bpy.data.materials.new(name);m.use_nodes=True
 m.diffuse_color=linear(code)
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 bs.location=(180,260);nt.nodes.get('Material Output').location=(490,240)
 for key,value in {'Base Color':m.diffuse_color,'Roughness':roughness,'Metallic':metal,'Specular IOR Level':.292,'Sheen Weight':fuzz,'Sheen Tint':tuple(c**.55 for c in m.diffuse_color),'Subsurface Weight':sss,'Subsurface Scale':.00195,'Subsurface Radius':(1.0,.4,.21)}.items():
  bs.inputs[key].default_value=value
 if noise:
  tc=nt.nodes.new('ShaderNodeTexCoord');tc.location=(-730,-220)
  gr=nt.nodes.new('ShaderNodeTexNoise');gr.location=(-495,-217)
  gr.inputs['Scale'].default_value=noise;gr.inputs['Detail'].default_value=2.7
  relief=nt.nodes.new('ShaderNodeBump');relief.location=(-192,-215)
  relief.inputs['Distance'].default_value=.117/noise
  relief.inputs['Strength'].default_value=.275
  nt.links.new(tc.outputs['Object'],gr.inputs['Vector']);nt.links.new(gr.outputs['Fac'],relief.inputs['Height'])
  nt.links.new(relief.outputs[0],bs.inputs['Normal'])
 if tex:
  mapnode=nt.nodes.new('ShaderNodeTexImage');mapnode.location=(-284,412)
  mapnode.image=bpy.data.images.load(str(D/tex),check_existing=True)
  nt.links.new(mapnode.outputs[0],bs.inputs['Base Color'])
  nt.nodes.active=mapnode
 return m
def attach(name,dat):
 obj=bpy.data.objects.new(name,dat);active.objects.link(obj)
 return obj
def mesh(name,verts,faces,material,sub=0,uv=None,flip=False):
 data=bpy.data.meshes.new(name)
 data.from_pydata(np.asarray(verts,dtype='f')/1000,[],[tuple(f[::-1]) for f in faces] if flip else list(faces))
 data.update()
 data.materials.append(material)
 data.polygons.foreach_set('use_smooth',np.full(len(data.polygons),True))
 if uv is not None:
  perface=data.uv_layers.new(name='UVMap')
  indices=np.empty(len(data.loops),dtype=np.int32);data.loops.foreach_get('vertex_index',indices)
  perface.data.foreach_set('uv',np.asarray(uv,'f').reshape(-1,2)[indices].ravel())
 o=attach(name,data)
 if sub:
  md=o.modifiers.new('Catmull-Clark','SUBSURF')
  md.levels=md.render_levels=sub;md.use_limit_surface=False;md.uv_smooth='PRESERVE_BOUNDARIES'
 return o
def grid(name,rows,material,sub=0,loop=True,caps=False,flip=False,uv=None):
 a=np.asarray(rows,'f')
 n,m,_=a.shape
 ix=np.arange(m*n).reshape(n,m)
 polys=np.stack([ix[:-1],np.roll(ix[:-1],-1,axis=1),np.roll(ix[1:],-1,axis=1),ix[1:]],axis=2)
 faces=polys[:,:m if loop else m-1].reshape(-1,4).tolist()
 if caps:faces.extend([ix[0,::-1].tolist(),ix[-1].tolist()])
 return mesh(name,a.reshape(-1,3),faces,material,sub,uv,flip)
def ball(name,pos,radii,material,rot=None):
 ca,sa=np.cos(np.arange(32)*pi/16),np.sin(np.arange(32)*pi/16)
 z=np.linspace(-pi/2+.006,pi/2-.006,21)[:,None]
 xyz=np.stack([np.cos(z)*ca,np.cos(z)*sa,np.sin(z)+ca*0],axis=2)*radii
 if rot:xyz=xyz@np.asarray(mathutils.Euler(rot).to_matrix()).T
 return grid(name,xyz+pos,material,0,True,True)
def tube(name,points,radius,material,loop=False,sides=8,sub=0):
 pts=np.array(points,'f')
 tangents=np.roll(pts,-1,axis=0)-np.roll(pts,1,axis=0)
 if not loop:tangents[0]=pts[1]-pts[0];tangents[-1]=pts[-1]-pts[-2]
 frame=P(tangents[0]).orthogonal().normalized()
 C=[];S=[]
 for axis in tangents:
  side=P(axis).normalized().cross(frame).normalized()
  frame=side.cross(P(axis)).normalized()
  C.append(frame);S.append(side)
 theta=np.arange(sides)*tau/sides
 radii=np.broadcast_to(radius,(len(pts),))[:,None,None]
 rings=pts[:,None,:]+radii*(np.array(C)[:,None,:]*np.cos(theta)[None,:,None]+np.array(S)[:,None,:]*np.sin(theta)[None,:,None])
 if loop:rings=np.concatenate([rings,rings[:1]],axis=0)
 return grid(name,rings,material,sub,True,not loop)
def cubic(p,t):
 a=int(max(0,min(len(p)-2,floor(t))))
 f=float(max(0,min(1,t-a)))
 v,w,y,z=[P(p[min(len(p)-1,max(0,a+i))]) for i in [-1,0,1,2]]
 return .5*((w*2)+f*((y-v)+f*((v*2-w*5+y*4-z)+f*(w*3-v-y*3+z))))
def smooth(p,n=4):
 return [cubic(p,q/n) for q in range(n*(len(p)-1)+1)]
def new_part(section,src):
 group(section)
 context=globals().copy()
 exec(compile(Path(src).read_text(),src,'exec'),context)
 print('Generated',section,flush=True)
 return context
new_part('01 • Head','features.py')
new_part('02 • Frames','optics.py')
new_part('03 • Hair','parting.py')
if 'study' not in args:
 outfit=new_part('04 • Puffer and shirt','outerwear.py')
 group('05 • School backpack')
 outfit['schoolbag']()
 include_mark=True
 handctx=new_part('06 • Hands','hands.py')
 new_part('07 • Trousers and trainers','legs.py')
exec(Path('pose.py').read_text())
group('08 • Lights and cameras')
exec(Path('light.py').read_text())

import os,bpy,bmesh,numpy as np,random,mathutils
from math import *
from mathutils import Vector as P,Matrix,Euler
D=os.path.dirname(os.path.abspath(__file__))+os.sep
O=os.path.join(D,'output','')
os.makedirs(O,exist_ok=True)
os.chdir(D);random.seed(90)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Attic room • restored'
sc.render.engine='CYCLES';sc.cycles.samples=36;sc.cycles.max_bounces=5;sc.cycles.use_denoising=False
sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
def color(s):return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(s))+(1.,)
def mat(name,s='ffffff',r=.48,met=0,tex=None,glow=0,alpha=1,grain=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=color(s)
 nt=m.node_tree;p=nt.nodes['Principled BSDF']
 p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=met
 p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Specular IOR Level'].default_value=.31
 if glow:p.inputs['Emission Color'].default_value=color(s);p.inputs['Emission Strength'].default_value=glow
 if alpha<1:
  p.inputs['Alpha'].default_value=alpha
  m.surface_render_method='BLENDED'
 if tex:
  t=nt.nodes.new('ShaderNodeTexImage');t.location=(-715,325)
  t.image=bpy.data.images.load(D+tex,check_existing=True);nt.links.new(t.outputs[0],p.inputs['Base Color'])
  if glow:nt.links.new(t.outputs[0],p.inputs['Emission Color'])
  if os.path.isfile(tex.split('.')[0]+'_N.jpg'):
   tx=nt.nodes.new('ShaderNodeTexImage');tx.location=(-715,-110)
   tx.image=bpy.data.images.load(D+tex.split('.')[0]+'_N.jpg',check_existing=True);tx.image.colorspace_settings.name='Non-Color'
   nm=nt.nodes.new('ShaderNodeNormalMap');nm.location=(-350,-110);nm.inputs['Strength'].default_value=.86
   nt.links.new(tx.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],p.inputs['Normal'])
  nt.nodes.active=t
 if grain:
  tx=nt.nodes.new('ShaderNodeTexNoise');tx.location=(-675,-94)
  tc=nt.nodes.new('ShaderNodeTexCoord');tc.location=(-956,-61);nt.links.new(tc.outputs['Object'],tx.inputs['Vector']);tx.inputs['Scale'].default_value=grain
  b=nt.nodes.new('ShaderNodeBump');b.location=(-314,-100);b.inputs['Strength'].default_value=.31;b.inputs['Distance'].default_value=.00014
  nt.links.new(tx.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
 return m
pine,oak,cherry,maple,honey=[mat(n,c,r,tex=n+'.jpg') for n,c,r in zip(['Pine','Oak','Cherry','Maple','Honey'],['ba7735','847773','753b26','ddbb8b','cd873a'],[.345,.53,.35,.454,.43])]
black=mat('Graphite','17171d',.5);eb=mat('Charcoal','262632',.46);ink=mat('Dark rubber','08090d',.64)
wall=mat('Warm grey linen','cabeb7',.82,grain=1250)
white=mat('Off-white','f0ece3',.52);ivory=mat('Ivory','f2ebd6',.63);brown=mat('Inset','452816',.4)
iron=mat('Powder-coated steel','282627',.38,.63);steel=mat('Brushed nickel','b9b7b2',.27,.87);gold=mat('Trophy brass','deb15b',.21,.83)
red=mat('Red','bd3644');green=mat('Green','37715c');cyan=mat('Cyan','08edf6',.36,glow=3.35);navy=mat('Wool blend','161f35',.74,grain=1220)
linen=mat('Shirt','fbf8ef',.77,grain=1444)
def group(name):
 global col
 col=bpy.data.collections.new(name);sc.collection.children.link(col)
def mesh(n,v,fs,m,uv=None,sm=False,b=0):
 me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(v)*.001,[],fs);me.materials.append(m);me.update()
 o=bpy.data.objects.new(n,me);col.objects.link(o)
 if uv is not None:
  at=me.uv_layers.new(name='Surface');at.data.foreach_set('uv',np.asarray(uv,dtype='f').ravel())
 if sm or b:me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
 if b:
  be=o.modifiers.new('Softened edges','BEVEL');be.width=b*.001;be.segments=3 if b>=9 else 2;be.limit_method='ANGLE';be.harden_normals=True
  nm=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');nm.keep_sharp=True
 return o
def box(n,pos,size,m,b=0,rot=None):
 X,Y,Z=size
 points=[(X*x/2,Y*y/2,Z*z/2) for z in (-1,1)for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 tex=[];u=random.uniform(.017,.168);v=random.uniform(.03,.46)
 for f in fs:
  keys=sorted([j for j in range(3) if any(points[i][j]!=points[f[0]][j] for i in f)],key=lambda i:-size[i])
  for i in f:
   a,c=keys
   tex.append((u+(points[i][a]+size[a]/2)*.82/(max(460,size[a])),v+(points[i][c]+size[c]/2)*.51/max(223,size[c])))
 o=mesh(n,points,fs,m,tex,b=b)
 o.location=P(pos)*.001
 if rot:o.rotation_euler=rot
 return o
def face(n,p,m):
 return mesh(n,p,[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)])
def seq(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def grid(n,rows,m,closed=True,caps=True,rev=False,texture=False):
 w=len(rows[0]);h=len(rows)
 fs=[];uv=[]
 for i in range(h-1):
  for j in range(w-int(not closed)):
   f=(i*w+j,i*w+(j+1)%w,(i+1)*w+(j+1)%w,(i+1)*w+j);f=f[::-1] if rev else f;fs.append(f)
   if texture:uv.extend([(k%w/(w-1),k//w/(h-1))for k in f])
 if caps:fs.extend([tuple(range(w-1,-1,-1)),tuple(range((h-1)*w,h*w))])
 return mesh(n,np.asarray(rows).reshape(-1,3),fs,m,uv if texture else None,True)
def circ(n):return [i*tau/n for i in range(n)]
def sp(x,k):return copysign(abs(x)**k,x)
def ball(n,pos,r,m,k=1,seg=20,rot=None):
 rows=[[(r[0]*sp(cos(t)*cos(a),k),r[1]*sp(cos(t)*sin(a),k),r[2]*sp(sin(t),k))for a in circ(seg)] for t in seq(-pi/2+.001,pi/2-.001,seg//2)]
 o=grid(n,rows,m);o.location=P(pos)*.001
 if rot:o.rotation_euler=rot
 return o
def tube(n,pts,r,m,seg=10,loop=False):
 rows=[];arr=list(map(P,pts))
 for i,p in enumerate(arr):
  d=(arr[(i+1)%len(arr) if loop else min(i+1,len(arr)-1)]-arr[i-1 if loop else max(0,i-1)]).normalized()
  if not i:u=d.orthogonal().normalized()
  v=d.cross(u).normalized();u=v.cross(d)
  rr=r[i] if isinstance(r,list)else r
  rows.append([p+rr*(cos(t)*u+sin(t)*v)for t in circ(seg)])
 if loop:rows.append(rows[0])
 return grid(n,rows,m,caps=not loop)
def cable(n,pts,r,m,seg=8):
 curve=[]
 for i in range(len(pts)-1):
  a,b,c,d=map(P,[pts[max(i-1,0)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]])
  for t in seq(0,1,5)[:-1]:curve.append(b+t*t*(3-2*t)*(c-b)+.5*t*(1-t)*((1-t)*(c-a)-t*(d-b)))
 return tube(n,curve+[pts[-1]],r,m,seg)
def ring(n,c,a,b,r,m,seg=36):return tube(n,[P(c)+P(a)*cos(t)+P(b)*sin(t)for t in circ(seg)],r,m,8,True)
def solid(o,t):
 md=o.modifiers.new('Hem','SOLIDIFY');md.thickness=t*.001;return o
exec(open('shell.py').read())
exec(open('furniture.py').read())
exec(open('desk.py').read())
exec(open('final.py').read())

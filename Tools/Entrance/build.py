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
run('primitives')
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

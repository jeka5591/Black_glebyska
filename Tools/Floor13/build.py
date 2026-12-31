"""13 этаж. Blender +Z up, +Y towards the flats. All sizes in metres."""
import sys,os,random,math,bpy,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as P,Matrix
from contextlib import contextmanager
from collections import defaultdict
D=Path(__file__).parent.resolve()
os.chdir(D)
OUT=Path(os.environ.get('MODEL_OUT',D.parent.parent/'Models/Floor13')).resolve()
OUT.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def run(name):
 src=D/(name+'.py')
 exec(compile(src.read_text(),str(src),'exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='13 этаж'
sc.render.engine='CYCLES';sc.cycles.samples=64;sc.cycles.max_bounces=6
sc.cycles.diffuse_bounces=4
sc.cycles.glossy_bounces=3
sc.cycles.sample_clamp_indirect=7
sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.018
sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.unit_settings.system='METRIC'
random.seed(1313)
R=random.uniform
I=Matrix.Identity(4)
T=I.copy()
run('../Entrance/primitives')

def apply():
 buildmesh()
 bpy.ops.object.select_all(action='SELECT')
 bpy.context.view_layer.objects.active=next(iter(objects.values()))[0]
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

# Distances in metres. Lift spacing and clear widths match the lower landing.
W,H=.9975,2.625
LIFTS=(('Lift_A',.871,.862),('Lift_B',2.576,.824))
VEST, PASSAGE, END=4.205,4.38,5.935
WEST,EAST=-2.765,3.13
SOUTH=-1.73
CROSS=(PASSAGE+END)*.5
PERIMETER=.16
for script in ('palette','profiles','shell','lift','joinery','apartments','utility','services'):
 run(script)
apply()
# This opening is a view into the refuse room only. Keep the leaf fixed
# in the editor as well as in the Godot collision layout.
door=objects['ServiceDoor']
door.lock_location=(True,True,True)
door.lock_rotation=(True,True,True)
door.lock_scale=(True,True,True)
root=bpy.data.objects.new('13 этаж',None)
sc.collection.objects.link(root)
root.empty_display_size=.15
for obj in objects.values():
 if not obj.parent:obj.parent=root
run('light')
if 'save' in args:run('save')

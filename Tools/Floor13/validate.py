"""Run in Blender with the packed .blend open. Check the actual geometry and adjacent GLB."""
from mathutils import Vector
from pathlib import Path
import bpy,struct,json,math

sc=bpy.context.scene
objects=bpy.data.objects
deps=bpy.context.evaluated_depsgraph_get()
def ray(a,b):
 v=Vector(b)-Vector(a)
 hit,p,n,i,o,T=sc.ray_cast(deps,Vector(a),v.normalized(),distance=v.length)
 return (o.name,p) if hit else (None,None)
def check_lift(label,axis,width):
 count=0
 for side in (-1,1):
  for u in (0,.001,.012,.22,width/2-.006,width/2-.004,width/2-.001):
   for z in (.0168,.018,.0195,.022,.49,1.57,1.992,1.995,1.999):
    a=Vector((-.9975-.098,axis+side*u,z))
    for across in (-3,-.6,0,.6,3):
     for height in (-4,0,3):
      hit,_=ray(a,a+Vector((-.195,.195*across,.195*height)))
      assert hit in (label+'_Portal',label+'_Left',label+'_Right'),('Open shaft',a,across,height,hit)
      count+=1
 print(label,'sealed on',count,'oblique rays')
def check_walk():
 for x in [-.636,-.513,-.334,-.15,.011,.036]:
  for z in [.031,.08,.51,1.052,1.475,1.86]:
   hit,_=ray((x,.224,z),(x,5.646,z))
   assert hit is None,('Obstructed access to flats',x,z,hit)
 for y in [4.78,4.929,5.21,5.49]:
  for z in [.061,.18,.77,1.41,1.91]:
   hit,_=ray((-2.534,y,z),(2.931,y,z))
   assert hit is None,('Obstructed corridor',y,z,hit)
 for line in [[(-.16,.19+j*.021) for j in range(244)], [(-2.51+j*.021,5.155) for j in range(256)]]:
  heights=[]
  for x,y in line:
   hit,p=ray((x,y,.23),(x,y,-.15))
   assert hit and p.z>=-.0002,('Gap in floor',x,y,p)
   heights.append(p.z)
  assert max(heights)-min(heights)<.026
 leaf=objects['ServiceDoor']
 leaf.rotation_euler.z=-math.pi/2
 bpy.context.view_layer.update()
 for x in [-.45,-.295,-.115,.06]:
  for z in [.06,.21,.76,1.15,1.8]:
   hit,_=ray((x,1.454,z),(x,-.723,z))
   assert hit is None,('Door opening',hit,x,z)
 leaf.rotation_euler.z=0
 bpy.context.view_layer.update()
 print('Clear lift hall, apartment corridor and service threshold')
def check_pack():
 assert sc.name=='13 этаж' and objects['13 этаж'].type=='EMPTY'
 for name in ['Hydrant_PK13','GalleryDoor','Hopper','Louvre','RoofHatch','Notice','Shift_List','ServiceDoor']+['Meter_'+str(i) for i in range(1,5)]:
  assert objects[name].parent.name=='13 этаж'
 files=[im for im in bpy.data.images if im.source=='FILE' and im.users]
 assert len(files)>=68
 for im in files:assert im.packed_file,im.name
 print('Packed images:',len(files))
 path=Path(bpy.data.filepath).with_suffix('.glb')
 with open(path,'rb') as f:
  magic,ver,size,nbytes,kind=struct.unpack('<4sIIII',f.read(20))
  assert magic==b'glTF' and ver==2 and size==path.stat().st_size
  d=json.loads(f.read(nbytes))
 assert all('bufferView' in img and 'uri' not in img for img in d['images'])
 assert len(d['images'])>=68 and all('uri' not in b for b in d['buffers'])
 assert 'animations' not in d and 'cameras' not in d
 root=d['scenes'][d.get('scene',0)]['nodes']
 assert len(root)==1 and d['nodes'][root[0]]['name']=='13 этаж'
 assert {node['name'] for node in d['nodes']}=={o.name for o in sc.objects if o.type in ('MESH','EMPTY')}
 tris=sum(d['accessors'][p['indices']]['count']//3 for m in d['meshes']for p in m['primitives'])
 print('Self-contained GLB:',tris,'triangles,',len(d['meshes']),'meshes')
check_lift('Lift_A',.871,.862)
check_lift('Lift_B',2.576,.824)
check_walk()
check_pack()
